"""CQ: evidence identity, completion-time checks and pulse blocking."""

import dataclasses
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                       "08_Robotics_Autonomous_Driving_and_Control"))
from evidence_edge_measurement_identity import MeasurementIdentity, BoundCalibration
from evidence_edge_reference_freshness import ReferenceEvidence, reference_age
from evidence_edge_acquisition_gate import authorize
from session_edge_calibration_lifetime import CalibrationSession
from session_edge_drift_envelope import drift_envelope
from cal_edge_tau_feasibility_bounds import TauBounds
import evidence_edge_bound_health_capstone as capstone


class IdentityTests(unittest.TestCase):
    def test_exact_identity_equality(self):
        self.assertEqual(MeasurementIdentity('A','v1','boot-1'), MeasurementIdentity('A','v1','boot-1'))

    def test_every_identity_field_matters(self):
        identity = MeasurementIdentity('A','v1','boot-1')
        for field, value in (("sensor_id",'B'), ("config_revision",'v2'), ("clock_domain",'boot-2')):
            self.assertNotEqual(identity, dataclasses.replace(identity, **{field:value}))

    def test_malformed_labels_rejected(self):
        for value in ('', ' ', 'x'*65, 'sensor/A', 'A\n', 12):
            with self.assertRaises(ValueError):
                MeasurementIdentity(value, 'v1', 'boot-1')

    def test_binding_requires_typed_values_and_is_frozen(self):
        with self.assertRaises(ValueError):
            BoundCalibration('A', CalibrationSession(.003,.0031,0))
        calibration, _ = capstone.evidence_fixtures()
        with self.assertRaises(dataclasses.FrozenInstanceError):
            calibration.identity = MeasurementIdentity('B','v1','boot-1')


class FreshnessTests(unittest.TestCase):
    def setUp(self):
        _, self.reference = capstone.evidence_fixtures()

    def test_age_and_inclusive_full_horizon_boundary(self):
        self.assertEqual(reference_age(self.reference, 10.5), .5)
        self.assertAlmostEqual(reference_age(self.reference, 11.9), 1.9)
        self.assertEqual(reference_age(self.reference, 12, 0), 2)

    def test_start_before_expiry_but_end_after_expiry_is_rejected(self):
        with self.assertRaises(ValueError):
            reference_age(self.reference, 11.95)

    def test_future_and_nonfinite_time_rejected(self):
        for now, duration in ((9,.1), (math.nan,.1), (10,math.inf), (10,-.1)):
            with self.assertRaises(ValueError):
                reference_age(self.reference, now, duration)

    def test_invalid_reference_fields_rejected(self):
        for kwargs in ({"completed_s":-1}, {"lifetime_s":0}, {"lifetime_s":61},
                       {"interval":TauBounds(.004,.003,15)}, {"identity":'A'}):
            with self.assertRaises(ValueError):
                dataclasses.replace(self.reference, **kwargs)


class AuthorizationTests(unittest.TestCase):
    def setUp(self):
        self.calibration, self.reference = capstone.evidence_fixtures()
        self.identity = self.calibration.identity

    def test_ready_keeps_full_current_drift_envelope(self):
        result = authorize(self.calibration, self.reference, self.identity, 10.5)
        self.assertEqual(result.status, "READY")
        self.assertEqual(result.envelope, drift_envelope(self.calibration.session, 10.5))

    def test_reference_identity_mismatch_rejected_even_if_request_matches(self):
        reference = dataclasses.replace(self.reference,
                     identity=dataclasses.replace(self.identity, sensor_id='B'))
        result = authorize(self.calibration, reference, self.identity, 10.5)
        self.assertEqual(result.status, "IDENTITY_REJECTED")
        self.assertIsNone(result.envelope)

    def test_reference_before_initial_calibration_rejected(self):
        calibration = dataclasses.replace(self.calibration, session=CalibrationSession(.003,.0031,11))
        self.assertEqual(authorize(calibration, self.reference, self.identity, 11.5).status,
                         "REFERENCE_ORDER_REJECTED")

    def test_current_session_must_cover_whole_pulse(self):
        calibration = dataclasses.replace(self.calibration,
                          session=CalibrationSession(.00298,.00304,0,10))
        reference = dataclasses.replace(self.reference, completed_s=9.9)
        self.assertEqual(authorize(calibration, reference, self.identity, 9.95).status,
                         "CALIBRATION_REJECTED")

    def test_historical_incompatibility_not_hidden_by_later_drift(self):
        calibration = dataclasses.replace(self.calibration, session=CalibrationSession(.00298,.00304,0))
        reference = dataclasses.replace(self.reference, completed_s=1, lifetime_s=60,
                                        interval=TauBounds(.00312,.00313,15))
        current = drift_envelope(calibration.session, 20)
        self.assertLess(current.low, reference.interval.low)
        self.assertGreater(current.high, reference.interval.high)
        result = authorize(calibration, reference, self.identity, 20)
        self.assertEqual(result.status, "REFERENCE_REJECTED")

    def test_stale_reference_not_renewed_by_reusing_session(self):
        result = authorize(self.calibration, self.reference, self.identity, 12)
        self.assertEqual(result.status, "REFERENCE_TIME_REJECTED")

    def test_time_grid_accepts_only_fresh_full_horizons(self):
        for now, ready in ((9,False),(10,True),(10.5,True),(11.9,True),(11.95,False),(12,False),(20,False)):
            result = authorize(self.calibration, self.reference, self.identity, now)
            self.assertEqual(result.status == "READY", ready)


class CapstoneTests(unittest.TestCase):
    def test_eight_health_and_evidence_outcomes(self):
        self.assertEqual([r.status for r in capstone.run()],
             ["PASS","FAIL","UNCERTAIN","REFERENCE_TIME_REJECTED",
              "IDENTITY_REJECTED","IDENTITY_REJECTED","IDENTITY_REJECTED","REFERENCE_TIME_REJECTED"])

    def test_five_blocked_cases_never_acquire_pulse(self):
        with patch.object(capstone, "generate_timed", wraps=capstone.generate_timed) as acquire:
            results = capstone.run()
        self.assertEqual(acquire.call_count, 3)
        self.assertTrue(all(r.bounds is None for r in results[3:]))

    def test_accepted_health_intervals_contain_true_component(self):
        for result, esr in zip(capstone.run(), (.5,1.04,1)):
            self.assertLessEqual(result.bounds.c_low, .04)
            self.assertGreaterEqual(result.bounds.c_high, .04)
            self.assertLessEqual(result.bounds.r_low, esr)
            self.assertGreaterEqual(result.bounds.r_high, esr)

    def test_rejected_result_never_looks_like_component_failure(self):
        results = capstone.run()
        self.assertTrue(all(r.status not in ('PASS','FAIL','UNCERTAIN') for r in results[3:]))


if __name__ == "__main__":
    unittest.main()
