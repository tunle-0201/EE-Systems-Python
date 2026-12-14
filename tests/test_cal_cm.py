"""CM: independent step calibration, bounded consistency and health pipeline."""

import dataclasses
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                      "08_Robotics_Autonomous_Driving_and_Control"))
from cal_edge_step_response_capture import StepData,generate_step
from cal_edge_log_decay_fit import fit_step
from cal_edge_tau_feasibility_bounds import bound_tau
from cal_edge_calibrated_sensor_capstone import run
from pulse_edge_capacitor_measurement import ADC_LSB


def exact_step(tau=0.003,offset=0):
    return StepData(3.3+offset,3.0+offset,
                    tuple((k*0.001,3.0+0.3*math.exp(-k*0.001/tau)+offset)
                          for k in range(1,16)),1e-10)


class CaptureTests(unittest.TestCase):
    def test_no_noise_capture_matches_exact_exponential_within_half_lsb(self):
        data=generate_step(noise_bound=0)
        for time,voltage in data.samples:
            actual=3.0+0.3*math.exp(-time/0.003)+0.001
            self.assertLessEqual(abs(voltage-actual),ADC_LSB/2+1e-14)
        self.assertAlmostEqual(data.voltage_error_bound,ADC_LSB/2)

    def test_final_level_is_independent_of_last_transient_sample(self):
        data=generate_step(noise_bound=0)
        self.assertGreater(data.samples[-1][1],data.final_voltage+0.001)
        self.assertEqual(len(data.samples),15)
        self.assertEqual(data,generate_step(noise_bound=0))

    def test_invalid_capture_parameters_rejected(self):
        for kwargs in ({"tau":0},{"slow_fraction":0.6},{"noise_bound":-1},{"offset":math.nan}):
            with self.assertRaises(ValueError):
                generate_step(**kwargs)


class FitTests(unittest.TestCase):
    def test_exact_exponential_recovers_tau_and_amplitude(self):
        result=fit_step(exact_step())
        self.assertAlmostEqual(result.tau,0.003,places=12)
        self.assertAlmostEqual(result.amplitude,0.3,places=12)
        self.assertLess(result.log_rms,1e-11)

    def test_common_offset_cancels_from_log_decay(self):
        baseline=fit_step(exact_step())
        shifted=fit_step(exact_step(offset=0.01))
        self.assertAlmostEqual(baseline.tau,shifted.tau,places=12)

    def test_samples_near_noise_floor_are_excluded_from_log_fit(self):
        data=generate_step(tau=0.0025)
        fitted=fit_step(data)
        self.assertLess(fitted.retained,len(data.samples))
        self.assertGreaterEqual(fitted.retained,5)

    def test_bad_clock_shape_and_weak_step_rejected(self):
        data=exact_step()
        for modified in (dataclasses.replace(data,samples=data.samples[:4]),
                         dataclasses.replace(data,samples=tuple(reversed(data.samples))),
                         dataclasses.replace(data,voltage_error_bound=0.1),
                         dataclasses.replace(data,samples=tuple((t,3.0) for t,_ in data.samples))):
            with self.assertRaises(ValueError):
                fit_step(modified)


class FeasibilityTests(unittest.TestCase):
    def test_exact_response_gives_tight_truth_containing_interval(self):
        interval=bound_tau(exact_step())
        self.assertLessEqual(interval.low,0.003)
        self.assertGreaterEqual(interval.high,0.003)
        self.assertLess(interval.high-interval.low,1e-9)

    def test_declared_noise_and_quantization_bounds_cover_many_tau_fixtures(self):
        for tau in (0.0025,0.003,0.0042):
            for seed in range(12):
                interval=bound_tau(generate_step(tau,seed=seed))
                self.assertLessEqual(interval.low,tau+1e-12)
                self.assertGreaterEqual(interval.high,tau-1e-12)
                self.assertEqual(interval.samples,15)

    def test_wider_error_bound_cannot_shrink_feasible_tau_interval(self):
        data=generate_step()
        narrow=bound_tau(data)
        wide=bound_tau(dataclasses.replace(data,voltage_error_bound=data.voltage_error_bound*2))
        self.assertLessEqual(wide.low,narrow.low)
        self.assertGreaterEqual(wide.high,narrow.high)

    def test_common_offset_preserves_feasible_tau(self):
        data=generate_step()
        shifted=dataclasses.replace(data,pre_voltage=data.pre_voltage+0.01,
                    final_voltage=data.final_voltage+0.01,
                    samples=tuple((t,v+0.01) for t,v in data.samples))
        first,second=bound_tau(data),bound_tau(shifted)
        self.assertAlmostEqual(first.low,second.low,places=12)
        self.assertAlmostEqual(first.high,second.high,places=12)

    def test_slow_exponential_mixture_has_no_common_one_pole_tau(self):
        data=generate_step(slow_fraction=0.2)
        point=fit_step(data)
        self.assertTrue(0.003<point.tau<0.012)
        with self.assertRaises(ValueError):
            bound_tau(data)

    def test_observation_outside_bounded_decay_envelope_rejected(self):
        data=generate_step()
        impossible=((data.samples[0][0],data.pre_voltage+0.1),)+data.samples[1:]
        with self.assertRaises(ValueError):
            bound_tau(dataclasses.replace(data,samples=impossible))


class IntegrationTests(unittest.TestCase):
    def test_independent_calibration_to_health_outcomes(self):
        results=run()
        self.assertEqual([r.health for r in results],["PASS","FAIL","CALIBRATION_REJECTED"])
        self.assertLess(results[0].tau_low,0.003)
        self.assertGreater(results[0].tau_high,0.003)
        self.assertAlmostEqual(results[0].corrected_esr,0.5,delta=0.01)

    def test_changed_sensor_tau_is_measured_instead_of_using_old_interval(self):
        changed=run()[1]
        self.assertGreater(changed.tau_low,0.0032)
        self.assertLess(changed.tau_low,0.0042)
        self.assertGreater(changed.tau_high,0.0042)
        self.assertGreater(changed.corrected_esr,1)

    def test_point_fit_cannot_override_interval_and_model_checks(self):
        results=run()
        # Shared final-level error can bias the log fit outside feasible bounds.
        self.assertGreater(results[0].point_tau,results[0].tau_high)
        rejected=results[2]
        self.assertIsNone(rejected.tau_low)
        self.assertIsNone(rejected.corrected_esr)
        self.assertEqual(rejected.health,"CALIBRATION_REJECTED")


if __name__=="__main__":
    unittest.main()
