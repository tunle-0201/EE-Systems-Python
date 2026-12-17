"""CP: lifetime, drift, consistency and bounded repeated health."""

import math
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                       "08_Robotics_Autonomous_Driving_and_Control"))
from session_edge_calibration_lifetime import CalibrationSession, age_at
from session_edge_drift_envelope import drift_envelope
from session_edge_reference_check import check_reference
from session_edge_interval_consensus import intersect_health
from session_edge_bounded_repetition import repeat_health
from cal_edge_tau_feasibility_bounds import TauBounds
from pulse_edge_bounded_health_gate import HealthBounds
import session_edge_health_capstone as health
import session_edge_repeated_health_capstone as repeated


class LifetimeTests(unittest.TestCase):
    def setUp(self):
        self.session = CalibrationSession(.00298, .00304, 10)

    def test_expiry_boundary_covers_entire_measurement(self):
        self.assertAlmostEqual(age_at(self.session, 69.9), 59.9)
        self.assertEqual(age_at(self.session, 70, 0), 60)
        with self.assertRaises(ValueError):
            age_at(self.session, 69.95)

    def test_reversed_clock_and_invalid_times_rejected(self):
        for now, duration in ((9, .1), (math.nan, .1), (10, -1), (10, 2)):
            with self.assertRaises(ValueError):
                age_at(self.session, now, duration)

    def test_bad_metadata_rejected(self):
        for args in ((0, .003, 0), (.004, .003, 0), (.003, .004, -1),
                     (.003, .004, 0, 0), (.003, .004, 0, math.inf)):
            with self.assertRaises(ValueError):
                CalibrationSession(*args)


class DriftTests(unittest.TestCase):
    def setUp(self):
        self.session = CalibrationSession(.00298, .00304, 0)

    def test_analytic_expansion_covers_duration(self):
        result = drift_envelope(self.session, 10)
        self.assertAlmostEqual(result.low, .00298-5e-6*10.1)
        self.assertAlmostEqual(result.high, .00304+5e-6*10.1)

    def test_zero_rate_and_monotonic_age(self):
        zero = drift_envelope(self.session, 10, rate=0)
        self.assertEqual((zero.low, zero.high), (.00298, .00304))
        early, late = drift_envelope(self.session, 10), drift_envelope(self.session, 30)
        self.assertLess(late.low, early.low)
        self.assertGreater(late.high, early.high)

    def test_truth_containment_for_bounded_drift_grid(self):
        for age in (0, 5, 10, 30, 59):
            interval = drift_envelope(self.session, age)
            for initial in (.00298, .003, .00304):
                for rate in (-5e-6, 0, 5e-6):
                    truth = initial+rate*(age+.1)
                    self.assertLessEqual(interval.low, truth+1e-15)
                    self.assertGreaterEqual(interval.high, truth-1e-15)

    def test_unbounded_or_expired_envelope_rejected(self):
        for now, rate in ((61, 5e-6), (10, -1), (10, math.nan), (10, .001)):
            with self.assertRaises(ValueError):
                drift_envelope(self.session, now, rate=rate)


class ReferenceTests(unittest.TestCase):
    def test_overlap_does_not_narrow_envelope(self):
        session = CalibrationSession(.00298, .00304, 0)
        result = check_reference(session, TauBounds(.003, .00301, 15), 10)
        self.assertEqual(result.status, "COMPATIBLE")
        self.assertEqual(result.envelope, drift_envelope(session, 10))

    def test_touching_intervals_are_compatible(self):
        session = CalibrationSession(.003, .0031, 0)
        self.assertEqual(check_reference(session, TauBounds(.0031, .0032, 15), 0, rate=0).status,
                         "COMPATIBLE")

    def test_disjoint_and_invalid_reference(self):
        session = CalibrationSession(.003, .0031, 0)
        self.assertEqual(check_reference(session, TauBounds(.004, .0041, 15), 10).status,
                         "REFERENCE_REJECTED")
        with self.assertRaises(ValueError):
            check_reference(session, TauBounds(.004, .003, 15), 10)


class SessionHealthTests(unittest.TestCase):
    def test_five_session_outcomes(self):
        self.assertEqual([r.status for r in health.run()],
                         ["PASS", "FAIL", "UNCERTAIN", "CALIBRATION_REJECTED", "REFERENCE_REJECTED"])

    def test_rejected_sessions_never_acquire_pulse(self):
        with patch.object(health, "generate_timed", wraps=health.generate_timed) as acquire:
            results = health.run()
        self.assertEqual(acquire.call_count, 3)
        self.assertTrue(all(r.bounds is None for r in results[3:]))

    def test_joint_health_truth_coverage_across_age_and_tau(self):
        session, reference = health.fixtures()
        for now in (5, 10, 20):
            envelope = drift_envelope(session, now)
            for tau in (envelope.low, .00303, envelope.high):
                for esr in (.5, 1, 1.04):
                    result = health.evaluate(session, reference, now, tau=tau, esr=esr)
                    self.assertLessEqual(result.bounds.c_low, .04)
                    self.assertGreaterEqual(result.bounds.c_high, .04)
                    self.assertLessEqual(result.bounds.r_low, esr)
                    self.assertGreaterEqual(result.bounds.r_high, esr)


class ConsensusTests(unittest.TestCase):
    def setUp(self):
        self.first = HealthBounds(.039, .041, .48, .52)
        self.second = HealthBounds(.040, .042, .49, .53)

    def test_analytic_intersection_and_commutativity(self):
        result = intersect_health(self.first, self.second)
        self.assertEqual(result, HealthBounds(.040, .041, .49, .52))
        self.assertEqual(result, intersect_health(self.second, self.first))

    def test_identical_systematic_bounds_do_not_shrink(self):
        self.assertEqual(intersect_health(self.first, self.first), self.first)

    def test_contradictory_capacitance_or_esr_rejected(self):
        for other in (HealthBounds(.05, .06, .48, .52), HealthBounds(.039, .041, 1, 1.1)):
            with self.assertRaises(ValueError):
                intersect_health(self.first, other)

    def test_touching_intervals_remain_valid(self):
        other = HealthBounds(.041, .042, .52, .53)
        self.assertEqual(intersect_health(self.first, other), HealthBounds(.041, .041, .52, .52))


class RepetitionTests(unittest.TestCase):
    def test_pass_and_fail_require_minimum_two_runs(self):
        for interval, status in ((HealthBounds(.039,.041,.48,.52), "PASS"),
                                 (HealthBounds(.039,.041,1.1,1.2), "FAIL")):
            acquire = Mock(return_value=interval)
            result = repeat_health(acquire)
            self.assertEqual((result.status, result.runs), (status, 2))
            self.assertEqual(acquire.call_count, 2)

    def test_uncertain_systematic_bounds_exhaust_exact_budget(self):
        interval = HealthBounds(.039,.041,.98,1.02)
        acquire = Mock(return_value=interval)
        result = repeat_health(acquire, max_runs=3)
        self.assertEqual((result.status, result.runs), ("UNCERTAIN", 3))
        self.assertEqual(result.bounds, interval)
        self.assertEqual(acquire.call_count, 3)

    def test_contradiction_prevents_premature_pass(self):
        acquire = Mock(side_effect=[HealthBounds(.039,.041,.48,.52), HealthBounds(.05,.06,.48,.52)])
        result = repeat_health(acquire)
        self.assertEqual((result.status, result.runs), ("MEASUREMENT_REJECTED", 2))
        self.assertIsNone(result.bounds)

    def test_invalid_budget_does_not_acquire(self):
        acquire = Mock()
        for kwargs in ({"min_runs":1}, {"max_runs":17}, {"min_runs":3,"max_runs":2},
                       {"min_runs":True}, {"max_runs":4.0}):
            with self.assertRaises(ValueError):
                repeat_health(acquire, **kwargs)
        acquire.assert_not_called()

    def test_acquisition_error_propagates_without_retry(self):
        acquire = Mock(side_effect=ValueError("Session expired"))
        with self.assertRaises(ValueError):
            repeat_health(acquire)
        self.assertEqual(acquire.call_count, 1)


class RepeatedCapstoneTests(unittest.TestCase):
    def test_decisions_and_run_counts(self):
        self.assertEqual([(r.status, r.runs) for r in repeated.run()],
                         [("PASS",2), ("FAIL",2), ("UNCERTAIN",4)])

    def test_each_acquisition_rechecks_session_with_new_time(self):
        with patch.object(repeated, "evaluate", wraps=repeated.evaluate) as evaluate:
            repeated.run()
        self.assertEqual(evaluate.call_count, 8)
        times = [call.args[2] for call in evaluate.call_args_list]
        self.assertEqual(times, [10,10.2,10,10.2,10,10.2,10.4,10.6])

    def test_repeated_intersections_preserve_true_parameters(self):
        for result, esr in zip(repeated.run(), (.5, 1.04, 1)):
            self.assertLessEqual(result.bounds.c_low, .04)
            self.assertGreaterEqual(result.bounds.c_high, .04)
            self.assertLessEqual(result.bounds.r_low, esr)
            self.assertGreaterEqual(result.bounds.r_high, esr)


if __name__ == "__main__":
    unittest.main()
