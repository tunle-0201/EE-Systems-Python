"""CE: timer boundary arithmetic, scheduling, lease races and timed servo."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                      "08_Robotics_Autonomous_Driving_and_Control"))
from runtime_edge_wrapping_microsecond_timer import MASK,HALF,uint32,add_us,elapsed,reached
from runtime_edge_periodic_deadline_gate import PeriodicRelease,completion
from runtime_edge_command_lease import CommandLease
from runtime_edge_deadline_servo_capstone import run


class TimerTests(unittest.TestCase):
    def test_unsigned_elapsed_and_add_across_wrap(self):
        self.assertEqual(elapsed(0x20,0xfffffff0),48)
        self.assertEqual(add_us(0xfffffff0,48),0x20)
        self.assertEqual(elapsed(100,100),0)
        self.assertEqual(elapsed(HALF-1,0),HALF-1)

    def test_deadline_ordering_before_at_after_and_wrap(self):
        self.assertFalse(reached(999,1000))
        self.assertTrue(reached(1000,1000))
        self.assertTrue(reached(1001,1000))
        self.assertFalse(reached(0xfffffff0,0x20))
        self.assertTrue(reached(0x20,0xfffffff0))

    def test_half_range_and_backwards_elapsed_rejected(self):
        for now,then in ((HALF,0),(999,1000)):
            with self.assertRaises(ValueError):
                elapsed(now,then)
        with self.assertRaises(ValueError):
            reached(HALF,0)
        with self.assertRaises(ValueError):
            add_us(0,HALF)

    def test_invalid_counter_words_and_spans(self):
        for value in (-1,MASK+1,1.0,True):
            with self.assertRaises(ValueError):
                uint32(value)
        for span in (-1,1.5,True):
            with self.assertRaises(ValueError):
                add_us(0,span)


class ReleaseTests(unittest.TestCase):
    def test_absolute_releases_do_not_drift_with_execution_duration(self):
        scheduler=PeriodicRelease()
        self.assertEqual(scheduler.poll(0).scheduled,0)
        for k in range(1,20):
            self.assertIsNone(scheduler.poll((k-1)*1000+200))
            release=scheduler.poll(k*1000)
            self.assertEqual((release.scheduled,release.skipped),(k*1000,0))

    def test_skip_backlog_returns_latest_release_and_preserves_phase(self):
        scheduler=PeriodicRelease()
        scheduler.poll(0)
        result=scheduler.poll(3400)
        self.assertEqual((result.scheduled,result.skipped),(3000,2))
        self.assertEqual(scheduler.next,4000)
        self.assertIsNone(scheduler.poll(3400))
        self.assertEqual(scheduler.poll(4000).scheduled,4000)

    def test_phase_and_skip_behavior_across_uint32_wrap(self):
        start=0xffffff00
        scheduler=PeriodicRelease(start)
        self.assertEqual(scheduler.poll(start).scheduled,start)
        result=scheduler.poll(add_us(start,3400))
        self.assertEqual(elapsed(result.scheduled,start),3000)
        self.assertEqual(result.skipped,2)
        self.assertEqual(elapsed(scheduler.next,start),4000)

    def test_deadline_policy_just_before_at_and_after(self):
        self.assertTrue(completion(100,1099).on_time)
        boundary=completion(100,1100)
        self.assertEqual((boundary.response_us,boundary.slack_us,boundary.on_time),(1000,0,False))
        self.assertEqual(completion(100,1200).slack_us,-100)
        self.assertEqual(completion(0xffffff00,add_us(0xffffff00,200)).response_us,200)

    def test_invalid_poll_preserves_scheduler_state(self):
        scheduler=PeriodicRelease(1000)
        before=(scheduler.next,scheduler.last_poll)
        with self.assertRaises(ValueError):
            scheduler.poll(999)
        self.assertEqual((scheduler.next,scheduler.last_poll),before)
        for period in (0,1000001,1.5):
            with self.assertRaises(ValueError):
                PeriodicRelease(period_us=period)


class LeaseTests(unittest.TestCase):
    def test_exact_expiry_publish_cannot_erase_timeout(self):
        lease=CommandLease()
        self.assertTrue(lease.publish(200,0,123))
        self.assertEqual(lease.poll(3199),123)
        self.assertFalse(lease.publish(3200,3000,456))
        self.assertEqual((lease.fault,lease.code),("EXPIRED",0))
        self.assertEqual(lease.refreshed,200)

    def test_fresh_publish_before_expiry_extends_lease(self):
        lease=CommandLease()
        lease.publish(200,0,123)
        self.assertTrue(lease.publish(3199,3000,-321))
        self.assertEqual(lease.poll(6198),-321)
        self.assertEqual(lease.poll(6199),0)

    def test_replay_release_does_not_refresh(self):
        lease=CommandLease()
        lease.publish(200,0,123)
        self.assertFalse(lease.publish(300,0,456))
        self.assertEqual((lease.refreshed,lease.code),(200,123))
        self.assertEqual(lease.poll(3200),0)

    def test_late_completion_does_not_refresh_or_change_command(self):
        lease=CommandLease()
        lease.publish(200,0,123)
        self.assertFalse(lease.publish(2000,1000,456))
        self.assertEqual((lease.refreshed,lease.code),(200,123))
        self.assertEqual(lease.poll(3200),0)

    def test_expiry_latches_even_when_task_resumes(self):
        lease=CommandLease()
        lease.publish(200,0,123)
        self.assertEqual(lease.poll(10000),0)
        self.assertFalse(lease.publish(10200,10000,456))
        self.assertEqual(lease.fault,"EXPIRED")

    def test_startup_timeout_without_any_publication(self):
        lease=CommandLease()
        self.assertIsNone(lease.fault)
        self.assertEqual(lease.poll(2999),0)
        self.assertEqual(lease.poll(3000),0)
        self.assertEqual(lease.fault,"EXPIRED")

    def test_wrap_does_not_extend_or_shorten_expiry(self):
        start=0xffffff00
        lease=CommandLease(start)
        self.assertTrue(lease.publish(add_us(start,200),start,123))
        self.assertEqual(lease.poll(add_us(start,3199)),123)
        self.assertEqual(lease.poll(add_us(start,3200)),0)

    def test_invalid_publication_is_atomic(self):
        lease=CommandLease()
        lease.publish(200,0,123)
        before=vars(lease).copy()
        for args in ((300,400,1),(300,100,32768),(100,0,1)):
            with self.assertRaises((ValueError,OverflowError)):
                lease.publish(*args)
            self.assertEqual(vars(lease),before)
        with self.assertRaises(ValueError):
            CommandLease(timeout_us=1000,max_response_us=1000)


class IntegrationTests(unittest.TestCase):
    def test_nominal_task_completes_all_releases_and_tracks(self):
        result=run()
        self.assertIsNone(result.expiry_us)
        self.assertEqual((result.missed_deadlines,result.skipped_releases),(0,0))
        self.assertEqual(result.accepted_commands,300)
        self.assertLess(result.nominal_rms,1e-5)
        self.assertAlmostEqual(result.final_velocity,0.003,delta=1e-5)

    def test_independent_expiry_precedes_stalled_task_finish_and_freezes_pi(self):
        result=run(stall=True)
        self.assertEqual(result.expiry_us,102200)
        self.assertLess(result.expiry_us,110000)
        self.assertEqual((result.missed_deadlines,result.skipped_releases),(1,9))
        self.assertEqual(result.accepted_commands,100)
        self.assertEqual(result.integral_after_expiry_change,0)
        self.assertLess(abs(result.final_velocity),1e-6)
        self.assertGreater(result.stop_tail_m,6e-5)
        self.assertLess(result.stop_tail_m,1e-4)

    def test_same_physical_result_with_counter_wrapping_during_run(self):
        for stall in (False,True):
            self.assertEqual(run(stall),run(stall,start=0xffff0000))


if __name__=="__main__":
    unittest.main()
