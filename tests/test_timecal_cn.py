"""CN: physical-time enclosures, calibration precision and blocked health."""

import dataclasses
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                       "08_Robotics_Autonomous_Driving_and_Control"))
from cal_edge_step_response_capture import generate_step
from cal_edge_tau_feasibility_bounds import bound_tau
from timecal_edge_timestamp_windows import TaggedStep, generate_tagged, time_windows
from timecal_edge_tau_time_bounds import timed_tau_bounds
from timecal_edge_precision_gate import assess_calibration
import timecal_edge_timed_health_capstone as capstone


class TimestampTests(unittest.TestCase):
    def test_window_matches_analytic_inverse_clock_model(self):
        capture = TaggedStep(generate_step())
        low, high = time_windows(capture)[0]
        self.assertAlmostEqual(low, (0.001-30e-6)/1.001)
        self.assertAlmostEqual(high, (0.001+30e-6)/0.999)

    def test_physical_times_contained_at_clock_and_edge_extremes(self):
        for clock in (-0.001, 0, 0.001):
            for edge in (-20e-6, 0, 20e-6):
                capture = generate_tagged(clock_error=clock, edge_error=edge,
                                          sample_error_bound=10e-6)
                for k, (low, high) in enumerate(time_windows(capture), 1):
                    self.assertLessEqual(low, k*0.001+1e-15)
                    self.assertGreaterEqual(high, k*0.001-1e-15)

    def test_origin_crossing_and_ambiguous_sample_order_rejected(self):
        capture = TaggedStep(generate_step())
        for modified in (dataclasses.replace(capture, edge_bound_s=0.002),
                         dataclasses.replace(capture, sample_bound_s=0.0005)):
            with self.assertRaises(ValueError):
                time_windows(modified)

    def test_invalid_bounds_and_injections_rejected(self):
        capture = TaggedStep(generate_step())
        for modified in (dataclasses.replace(capture, clock_fraction_bound=math.nan),
                         dataclasses.replace(capture, clock_fraction_bound=0.11),
                         dataclasses.replace(capture, edge_bound_s=-1e-6),
                         dataclasses.replace(capture, sample_bound_s=math.inf)):
            with self.assertRaises(ValueError):
                time_windows(modified)
        for kwargs in ({"clock_error": 0.002}, {"edge_error": 30e-6},
                       {"sample_error_bound": -1e-6}, {"edge_error": math.nan}):
            with self.assertRaises(ValueError):
                generate_tagged(**kwargs)


class TimedBoundTests(unittest.TestCase):
    def test_zero_timing_budget_reduces_to_cm(self):
        data = generate_step()
        timed = timed_tau_bounds(TaggedStep(data, 0, 0, 0))
        self.assertEqual(timed, bound_tau(data))

    def test_truth_coverage_across_108_voltage_and_timing_fixtures(self):
        for tau in (0.0025, 0.003, 0.0042):
            for clock in (-0.001, 0, 0.001):
                for edge in (-20e-6, 0, 20e-6):
                    for seed in range(4):
                        capture = generate_tagged(tau, clock_error=clock, edge_error=edge,
                                                  sample_error_bound=10e-6, seed=seed)
                        interval = timed_tau_bounds(capture)
                        self.assertLessEqual(interval.low, tau+1e-12)
                        self.assertGreaterEqual(interval.high, tau-1e-12)

    def test_widening_time_budget_cannot_shrink_tau_enclosure(self):
        capture = generate_tagged()
        narrow = timed_tau_bounds(capture)
        wide = timed_tau_bounds(dataclasses.replace(capture, edge_bound_s=0.0003,
                                                    sample_bound_s=0.0001))
        self.assertLessEqual(wide.low, narrow.low)
        self.assertGreaterEqual(wide.high, narrow.high)

    def test_unaccounted_clock_scale_can_exclude_true_tau(self):
        capture = generate_tagged(clock_error=0.01, clock_bound=0.02,
                                  edge_error=0, edge_bound=0,
                                  sample_error_bound=0, sample_bound=0)
        naive = bound_tau(capture.data)
        timed = timed_tau_bounds(capture)
        self.assertGreater(naive.low, 0.003)
        self.assertLessEqual(timed.low, 0.003)
        self.assertGreaterEqual(timed.high, 0.003)

    def test_incompatible_decay_rejected_despite_timing_allowance(self):
        with self.assertRaises(ValueError):
            timed_tau_bounds(generate_tagged(slow_fraction=0.2))

    def test_impossible_voltage_is_not_repaired_by_timing_bounds(self):
        capture = generate_tagged()
        data = capture.data
        samples = ((data.samples[0][0], data.pre_voltage+0.1),)+data.samples[1:]
        with self.assertRaises(ValueError):
            timed_tau_bounds(dataclasses.replace(capture, data=dataclasses.replace(data, samples=samples)))


class PrecisionGateTests(unittest.TestCase):
    def test_policy_threshold_is_inclusive(self):
        capture = generate_tagged()
        ready = assess_calibration(capture)
        self.assertEqual(ready.status, "READY")
        self.assertEqual(assess_calibration(capture, max_relative_width=ready.relative_width).status, "READY")
        self.assertEqual(assess_calibration(capture, max_relative_width=ready.relative_width*0.99).status,
                         "TIMING_UNRESOLVED")

    def test_broad_budget_preserves_interval_but_blocks_health(self):
        gate = assess_calibration(generate_tagged(edge_bound=0.0003, sample_bound=0.0001))
        self.assertEqual(gate.status, "TIMING_UNRESOLVED")
        self.assertGreater(gate.relative_width, 0.05)
        self.assertIsNotNone(gate.interval)

    def test_rejected_calibration_has_no_precision_or_interval(self):
        gate = assess_calibration(generate_tagged(slow_fraction=0.2))
        self.assertEqual(gate.status, "CALIBRATION_REJECTED")
        self.assertIsNone(gate.interval)
        self.assertIsNone(gate.relative_width)

    def test_invalid_policy_is_configuration_error(self):
        for policy in (0, -0.1, 1.1, math.nan, math.inf):
            with self.assertRaises(ValueError):
                assess_calibration(generate_tagged(), max_relative_width=policy)


class IntegrationTests(unittest.TestCase):
    def test_four_distinct_calibration_and_health_outcomes(self):
        results = capstone.run()
        self.assertEqual([r.status for r in results],
                         ["PASS", "FAIL", "TIMING_UNRESOLVED", "CALIBRATION_REJECTED"])
        self.assertAlmostEqual(results[0].corrected_esr, 0.5, delta=0.01)
        self.assertGreater(results[1].corrected_esr, 1)

    def test_blocked_calibrations_never_acquire_capacitor_pulse(self):
        with patch.object(capstone, "generate_filtered", wraps=capstone.generate_filtered) as acquire:
            results = capstone.run()
        self.assertEqual(acquire.call_count, 2)
        self.assertTrue(all(r.corrected_esr is None for r in results[2:]))

    def test_calibrated_intervals_cover_both_sensor_time_constants(self):
        results = capstone.run()
        for result, truth in zip(results, (0.003, 0.0042)):
            self.assertLessEqual(result.tau_low, truth)
            self.assertGreaterEqual(result.tau_high, truth)
            self.assertLessEqual(result.relative_width, 0.05)


if __name__ == "__main__":
    unittest.main()
