"""BZ regression: python -m unittest discover -s tests -v."""

import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                      "08_Robotics_Autonomous_Driving_and_Control"))
from contact_edge_force_sensor_calibration import ForceCalibration,ForceFrame
from latency_edge_timestamp_channel import TimestampChannel
from latency_edge_velocity_lag import VelocityLag
from latency_edge_force_sample_filter import ForceSamples
from latency_edge_loss_stop_policy import LossStopPolicy
from latency_edge_delayed_force_capstone import simulate


class ChannelTests(unittest.TestCase):
    def test_delay_keeps_acquisition_timestamp(self):
        channel=TimestampChannel()
        frame=ForceFrame(0,1000)
        channel.send(0,frame,0.05)
        self.assertIsNone(channel.receive(0.049))
        delivered=channel.receive(0.05)
        self.assertEqual(delivered,frame)
        self.assertEqual(delivered.acquired_at,0)

    def test_reorder_discards_older_arrival(self):
        channel=TimestampChannel()
        channel.send(0,ForceFrame(0,1000),0.020)
        channel.send(0.001,ForceFrame(0.001,1001),0.001)
        self.assertEqual(channel.receive(0.002).code,1001)
        self.assertIsNone(channel.receive(0.020))
        self.assertEqual(channel.discarded,1)

    def test_coalesces_ready_frames_and_equal_time_ties(self):
        channel=TimestampChannel()
        for k in range(3):
            channel.send(k*0.001,ForceFrame(k*0.001,1000+k),0.01-k*0.001)
        self.assertEqual(channel.receive(0.01).code,1002)
        self.assertEqual(channel.discarded,2)

    def test_capacity_and_invalid_times(self):
        channel=TimestampChannel(capacity=1)
        channel.send(0,ForceFrame(0,1000),0.01)
        with self.assertRaises(OverflowError):
            channel.send(0,ForceFrame(0,1001),0.02)
        self.assertEqual(len(channel.pending),1)
        for now,acquired,delay in ((0,0,-1),(0,1,0),(math.nan,0,0)):
            with self.assertRaises(ValueError):
                TimestampChannel().send(now,ForceFrame(acquired,1000),delay)

    def test_poll_clock_cannot_go_backwards(self):
        channel=TimestampChannel()
        channel.receive(1)
        with self.assertRaises(ValueError):
            channel.receive(0.9)


class ActuatorTests(unittest.TestCase):
    def test_exact_zoh_velocity_and_position(self):
        actuator=VelocityLag(0)
        actuator.step(0.01,0.001)
        decay=math.exp(-0.001/0.02)
        self.assertAlmostEqual(actuator.velocity,0.01*(1-decay))
        self.assertAlmostEqual(actuator.position,0.01*(0.001-0.02*(1-decay)))

    def test_split_step_same_constant_command(self):
        whole,split=VelocityLag(0),VelocityLag(0)
        whole.step(0.01,0.002)
        split.step(0.01,0.001)
        split.step(0.01,0.001)
        self.assertAlmostEqual(whole.velocity,split.velocity,places=14)
        self.assertAlmostEqual(whole.position,split.position,places=14)

    def test_zero_command_has_nonzero_stop_tail(self):
        actuator=VelocityLag(0)
        actuator.velocity=0.01
        actuator.step(0,0.001)
        self.assertGreater(actuator.velocity,0)
        self.assertGreater(actuator.position,0)
        for _ in range(999):
            actuator.step(0,0.001)
        self.assertAlmostEqual(actuator.position,0.01*0.02,places=12)

    def test_invalid_inputs_leave_state_unchanged(self):
        actuator=VelocityLag(0)
        for command,dt in ((math.nan,0.001),(0.02,0.001),(0,0),(0,0.1)):
            with self.assertRaises(ValueError):
                actuator.step(command,dt)
            self.assertEqual((actuator.position,actuator.velocity),(0,0))


class SampleTests(unittest.TestCase):
    def make(self):
        return ForceSamples(ForceCalibration(1000,100),cutoff_hz=20)

    def test_first_sample_and_nonuniform_acquisition_filter(self):
        samples=self.make()
        self.assertEqual(samples.update(ForceFrame(0,2000)),10)
        expected=10+(1-math.exp(-math.tau*20*0.004))*10
        self.assertAlmostEqual(samples.update(ForceFrame(0.004,3000)),expected)

    def test_held_value_age_keeps_growing(self):
        samples=self.make()
        self.assertIsNone(samples.age(0))
        samples.update(ForceFrame(0.001,2000))
        self.assertAlmostEqual(samples.age(0.051),0.05)
        self.assertAlmostEqual(samples.age(0.071),0.07)
        self.assertEqual(samples.force_n,10)

    def test_replay_clip_and_bad_time_preserve_filter(self):
        samples=self.make()
        samples.update(ForceFrame(0.001,2000))
        for frame in (ForceFrame(0.001,3000),ForceFrame(0,3000),ForceFrame(math.nan,3000),
                      ForceFrame(0.002,3000,True)):
            with self.assertRaises(ValueError):
                samples.update(frame)
            self.assertEqual((samples.force_n,samples.last_acquired),(10,0.001))


class PolicyTests(unittest.TestCase):
    def test_command_limit_and_slew(self):
        policy=LossStopPolicy()
        previous=0
        for k in range(100):
            value=policy.step(k/1000,k/1000,1)
            self.assertLessEqual(abs(value),0.01+1e-14)
            self.assertLessEqual(abs(value-previous),0.0002+1e-14)
            previous=value
        self.assertAlmostEqual(value,0.01)

    def test_timeout_checks_previous_acquisition_before_new_frame(self):
        policy=LossStopPolicy()
        for k in range(80):
            policy.step(k/1000,0,0.01)
            self.assertIsNone(policy.fault)
        value=policy.step(0.080,0.080,0.01)
        self.assertEqual(policy.fault,"TIMEOUT")
        self.assertFalse(policy.regulation_enabled)
        self.assertGreater(value,0)

    def test_startup_deadline_not_forgiven_by_late_first_frame(self):
        policy=LossStopPolicy()
        for k in range(80):
            self.assertEqual(policy.step(k/1000,None,0.01),0)
        self.assertEqual(policy.step(0.080,0.080,0.01),0)
        self.assertEqual(policy.fault,"TIMEOUT")

    def test_fault_latched_and_command_ramps_to_zero(self):
        policy=LossStopPolicy()
        for k in range(50):
            policy.step(k/1000,k/1000,0.01)
        for k in range(50,130):
            policy.step(k/1000,0.049,0.01)
        self.assertEqual(policy.fault,"TIMEOUT")
        self.assertGreater(policy.velocity,0)
        for k in range(130,190):
            policy.step(k/1000,k/1000,0.01)
        self.assertEqual(policy.velocity,0)
        self.assertFalse(policy.regulation_enabled)

    def test_bad_clock_or_future_acquisition_rejected_before_mutation(self):
        policy=LossStopPolicy()
        policy.step(0,0,0.01)
        previous=(policy.velocity,policy.last_tick,policy.accepted_acquired)
        for now,acquired in ((0,0),(0.004,0),(0.001,0.002),(math.nan,0)):
            with self.assertRaises(ValueError):
                policy.step(now,acquired,0.01)
            self.assertEqual((policy.velocity,policy.last_tick,policy.accepted_acquired),previous)


class IntegrationTests(unittest.TestCase):
    def test_gain_choice_matters_with_identical_delay_and_lag(self):
        lower,aggressive=simulate(),simulate(aggressive=True)
        self.assertIsNone(lower.fault)
        self.assertIsNone(aggressive.fault)
        self.assertLess(lower.force_rms,0.5)
        self.assertLess(lower.force_rms,aggressive.force_rms/2)
        self.assertLess(lower.peak_force,30)

    def test_dropout_latches_then_command_and_actual_velocity_decay(self):
        result=simulate(dropout=True)
        self.assertEqual(result.fault,"TIMEOUT")
        self.assertAlmostEqual(result.fault_time,2.078,places=6)
        self.assertGreater(result.command_zero_time,result.fault_time)
        self.assertGreater(result.post_fault_travel,0.00001)
        self.assertLess(abs(result.final_velocity),1e-8)


if __name__=="__main__":
    unittest.main()
