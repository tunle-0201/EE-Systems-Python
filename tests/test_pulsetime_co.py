"""CO: physical-time slope and C/ESR bounds through the acquisition chain."""

import dataclasses
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                       "08_Robotics_Autonomous_Driving_and_Control"))
from afe_edge_exact_ramp_filter import generate_filtered
from afe_edge_calibrated_health_bounds import filtered_bounds
from timecal_edge_timestamp_windows import generate_tagged
from timecal_edge_precision_gate import assess_calibration
from pulsetime_edge_tagged_capture import TimedPulse, generate_timed, pulse_windows
from pulsetime_edge_settled_slope import settled_slope
from pulsetime_edge_health_bounds import timed_health_bounds
import pulsetime_edge_clock_health_capstone as capstone


class CaptureTests(unittest.TestCase):
    def test_inverse_clock_windows_contain_all_physical_pulse_times(self):
        for clock in (-0.001, 0, 0.001):
            for edge in (-20e-6, 0, 20e-6):
                capture = generate_timed(clock_error=clock, edge_error=edge, sample_error_bound=10e-6)
                for k, (low, high) in enumerate(pulse_windows(capture), 1):
                    self.assertLessEqual(low, k*0.001+1e-15)
                    self.assertGreaterEqual(high, k*0.001-1e-15)

    def test_zero_timing_budget_preserves_exact_pulse_timestamps(self):
        data = generate_filtered()
        windows = pulse_windows(TimedPulse(data, 0, 0, 0))
        self.assertEqual(windows, tuple((t, t) for t, _ in data.samples))

    def test_bad_voltage_and_instrument_bounds_rejected(self):
        capture = generate_timed()
        for modified in (dataclasses.replace(capture, clock_fraction_bound=math.nan),
                         dataclasses.replace(capture, edge_bound_s=-1),
                         dataclasses.replace(capture, sample_bound_s=0.002),
                         dataclasses.replace(capture, edge_bound_s=0.002),
                         dataclasses.replace(capture, data=dataclasses.replace(capture.data, voltage_error_bound=-1)),
                         dataclasses.replace(capture, data=dataclasses.replace(capture.data, pre_voltage=6))):
            with self.assertRaises(ValueError):
                pulse_windows(modified)

    def test_injected_errors_must_fit_declared_budget(self):
        for kwargs in ({"clock_error": 0.002}, {"edge_error": math.inf},
                       {"sample_error_bound": 11e-6}, {"sample_error_bound": -1e-6}):
            with self.assertRaises(ValueError):
                generate_timed(**kwargs)


class SlopeTests(unittest.TestCase):
    def test_settling_uses_earliest_physical_time_not_recorded_tag(self):
        capture = generate_timed(clock_error=0, edge_error=0, sample_error_bound=0)
        slope = settled_slope(capture, tau_high=0.00325)
        windows = pulse_windows(capture)
        self.assertAlmostEqual(capture.data.samples[25][0], 8*0.00325)
        self.assertLess(windows[25][0], 8*0.00325)
        self.assertEqual(slope.first_low, windows[26][0])
        self.assertEqual(slope.samples, 74)

    def test_true_discharge_slope_is_enclosed(self):
        capture = generate_timed(actual_current=0.1)
        slope = settled_slope(capture, current_fraction=0)
        self.assertLessEqual(slope.q_low, 0.1/0.04)
        self.assertGreaterEqual(slope.q_high, 0.1/0.04)

    def test_insufficient_guaranteed_settled_samples_rejected(self):
        capture = generate_timed()
        data = dataclasses.replace(capture.data, samples=capture.data.samples[:27])
        with self.assertRaises(ValueError):
            settled_slope(dataclasses.replace(capture, data=data))

    def test_flat_voltage_cannot_resolve_discharge(self):
        capture = generate_timed()
        data = dataclasses.replace(capture.data, samples=tuple((t, 3.0) for t, _ in capture.data.samples))
        with self.assertRaises(ValueError):
            settled_slope(dataclasses.replace(capture, data=data))

    def test_invalid_current_tau_and_model_priors_rejected(self):
        for kwargs in ({"tau_high": 0}, {"tau_high": math.inf},
                       {"current_fraction": 1}, {"current_fraction": math.nan},
                       {"c_min_prior": 0}, {"r_max_prior": -1}):
            with self.assertRaises(ValueError):
                settled_slope(generate_timed(), **kwargs)


class HealthTests(unittest.TestCase):
    def test_zero_pulse_timing_budget_agrees_with_cl(self):
        data = generate_filtered()
        expected = filtered_bounds(data)
        result = timed_health_bounds(TimedPulse(data, 0, 0, 0))
        for name in ("c_low", "c_high", "r_low", "r_high"):
            self.assertAlmostEqual(getattr(result, name), getattr(expected, name), places=12)

    def test_288_joint_calibration_and_pulse_fixtures_contain_truth(self):
        for capacitance in (0.028, 0.040):
            for esr in (0.5, 1.04):
                for tau in (0.003, 0.0042):
                    for clock in (-0.001, 0, 0.001):
                        for edge in (-20e-6, 0, 20e-6):
                            for current in (0.099, 0.101):
                                for seed in range(2):
                                    gate = assess_calibration(generate_tagged(tau, clock_error=clock,
                                                  edge_error=-edge, sample_error_bound=10e-6, seed=seed))
                                    self.assertEqual(gate.status, "READY")
                                    pulse = generate_timed(capacitance, esr, tau=tau, clock_error=clock,
                                                  edge_error=edge, actual_current=current,
                                                  sample_error_bound=10e-6, seed=seed)
                                    interval = timed_health_bounds(pulse, tau_low=gate.interval.low,
                                                                   tau_high=gate.interval.high)
                                    self.assertLessEqual(interval.c_low, capacitance+1e-12)
                                    self.assertGreaterEqual(interval.c_high, capacitance-1e-12)
                                    self.assertLessEqual(interval.r_low, esr+1e-12)
                                    self.assertGreaterEqual(interval.r_high, esr-1e-12)

    def test_wider_timing_bounds_widen_health_at_fixed_retained_window(self):
        capture = generate_timed()
        capture = dataclasses.replace(capture, data=dataclasses.replace(capture.data,
                                      samples=capture.data.samples[39:]))
        narrow = timed_health_bounds(capture)
        wide = timed_health_bounds(dataclasses.replace(capture, clock_fraction_bound=0.002,
                                                        edge_bound_s=40e-6, sample_bound_s=20e-6))
        self.assertLessEqual(wide.c_low, narrow.c_low)
        self.assertGreaterEqual(wide.c_high, narrow.c_high)
        self.assertLessEqual(wide.r_low, narrow.r_low)
        self.assertGreaterEqual(wide.r_high, narrow.r_high)

    def test_common_voltage_offset_cancels_from_health_intervals(self):
        capture = generate_timed()
        shifted = dataclasses.replace(capture.data, pre_voltage=capture.data.pre_voltage+0.01,
                         samples=tuple((t, v+0.01) for t, v in capture.data.samples))
        first, second = timed_health_bounds(capture), timed_health_bounds(dataclasses.replace(capture, data=shifted))
        for name in ("c_low", "c_high", "r_low", "r_high"):
            self.assertAlmostEqual(getattr(first, name), getattr(second, name), places=12)

    def test_invalid_tau_interval_rejected(self):
        with self.assertRaises(ValueError):
            timed_health_bounds(generate_timed(), tau_low=0.004, tau_high=0.003)

    def test_negative_esr_observations_rejected(self):
        capture = generate_timed()
        data = dataclasses.replace(capture.data, samples=tuple((t, v+1) for t, v in capture.data.samples))
        with self.assertRaises(ValueError):
            timed_health_bounds(dataclasses.replace(capture, data=data))


class IntegrationTests(unittest.TestCase):
    def test_four_component_outcomes_and_two_calibration_blocks(self):
        self.assertEqual([r.status for r in capstone.run()], ["PASS", "FAIL", "UNCERTAIN", "FAIL",
                                                             "TIMING_UNRESOLVED", "CALIBRATION_REJECTED"])

    def test_blocked_calibrations_do_not_acquire_pulse(self):
        with patch.object(capstone, "generate_timed", wraps=capstone.generate_timed) as acquire:
            results = capstone.run()
        self.assertEqual(acquire.call_count, 4)
        self.assertTrue(all(r.bounds is None for r in results[4:]))

    def test_boundary_esr_remains_uncertain(self):
        result = capstone.run()[2]
        self.assertLess(result.bounds.r_low, 1)
        self.assertGreater(result.bounds.r_high, 1)
        self.assertEqual(result.status, "UNCERTAIN")

    def test_high_esr_failure_uses_lower_bound(self):
        result = capstone.run()[1]
        self.assertGreater(result.bounds.r_low, 1)
        self.assertEqual(result.status, "FAIL")


if __name__ == "__main__":
    unittest.main()
