"""CR: request snapshots and completion-time result gates."""

import dataclasses
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                       "08_Robotics_Autonomous_Driving_and_Control"))
from completion_edge_pulse_ticket import PulseTicket
from completion_edge_capture_record import CompletedPulse, validate_completion
import completion_edge_result_gate as gate
import completion_edge_health_capstone as capstone
from evidence_edge_bound_health_capstone import evidence_fixtures


class TicketTests(unittest.TestCase):
    def test_default_latency_deadline(self):
        ticket, _ = capstone.fixtures()
        self.assertEqual(ticket.deadline_s, 10.75)

    def test_reference_expiry_limits_deadline(self):
        calibration, reference = evidence_fixtures()
        ticket = PulseTicket(calibration, reference, calibration.identity, 11.8)
        self.assertEqual(ticket.deadline_s, 12)

    def test_calibration_expiry_limits_deadline(self):
        calibration, reference = evidence_fixtures()
        calibration = dataclasses.replace(calibration,
                         session=dataclasses.replace(calibration.session, lifetime_s=10.7))
        ticket = PulseTicket(calibration, reference, calibration.identity, 10.5)
        self.assertEqual(ticket.deadline_s, 10.7)

    def test_bad_or_stale_ticket_rejected(self):
        ticket, _ = capstone.fixtures()
        for kwargs in ({'latency_budget_s':.05}, {'latency_budget_s':math.nan},
                       {'issued_s':12}, {'issued_s':math.inf},
                       {'identity':dataclasses.replace(ticket.identity, clock_domain='boot-2')}):
            with self.assertRaises(ValueError):
                dataclasses.replace(ticket, **kwargs)

    def test_snapshot_is_immutable(self):
        ticket, _ = capstone.fixtures()
        with self.assertRaises(dataclasses.FrozenInstanceError):
            ticket.issued_s = 11


class RecordTests(unittest.TestCase):
    def test_complete_capture_validates_all_samples(self):
        _, record = capstone.fixtures()
        self.assertEqual(len(validate_completion(record)), 100)

    def test_short_completion_rejected(self):
        _, record = capstone.fixtures()
        with self.assertRaises(ValueError):
            validate_completion(dataclasses.replace(record, completed_s=10.55))

    def test_invalid_time_order_and_typed_metadata(self):
        _, record = capstone.fixtures()
        for kwargs in ({'started_s':11}, {'completed_s':math.nan}, {'started_s':-1},
                       {'identity':'sensor-A'}, {'capture':None}):
            with self.assertRaises(ValueError):
                dataclasses.replace(record, **kwargs)

    def test_malformed_capture_bounds_rejected(self):
        _, record = capstone.fixtures()
        capture = dataclasses.replace(record.capture, clock_fraction_bound=-1)
        with self.assertRaises(ValueError):
            validate_completion(dataclasses.replace(record, capture=capture))


class ResultGateTests(unittest.TestCase):
    def test_publication_deadline_is_inclusive(self):
        ticket, record = capstone.fixtures()
        self.assertEqual(gate.finalize(ticket, record, ticket.deadline_s).status, 'PASS')
        self.assertEqual(gate.finalize(ticket, record, ticket.deadline_s+1e-6).status, 'DEADLINE_REJECTED')

    def test_future_completion_or_start_before_issue_rejected(self):
        ticket, record = capstone.fixtures()
        self.assertEqual(gate.finalize(ticket, record, 10.59).status, 'DEADLINE_REJECTED')
        early = dataclasses.replace(record, started_s=10.4)
        self.assertEqual(gate.finalize(ticket, early, 10.62).status, 'DEADLINE_REJECTED')
        self.assertEqual(gate.finalize(ticket, record, math.nan).status, 'DEADLINE_REJECTED')

    def test_each_identity_field_checked_at_completion(self):
        ticket, record = capstone.fixtures()
        for field, value in (('sensor_id','sensor-B'), ('config_revision','v2'), ('clock_domain','boot-2')):
            changed = dataclasses.replace(record, identity=dataclasses.replace(record.identity, **{field:value}))
            self.assertEqual(gate.finalize(ticket, changed, 10.62).status, 'IDENTITY_REJECTED')

    def test_actual_start_reauthorization_uses_later_drift_envelope(self):
        ticket, record = capstone.fixtures()
        delayed = dataclasses.replace(record, started_s=10.52, completed_s=10.62)
        with patch.object(gate, 'authorize', wraps=gate.authorize) as authorize:
            result = gate.finalize(ticket, delayed, 10.64)
        self.assertEqual(result.status, 'PASS')
        self.assertEqual(authorize.call_args.args[3], 10.52)
        self.assertLessEqual(result.bounds.r_low, .5)
        self.assertGreaterEqual(result.bounds.r_high, .5)

    def test_no_inference_for_rejected_completions(self):
        ticket, record = capstone.fixtures()
        changed = dataclasses.replace(record, identity=dataclasses.replace(record.identity, sensor_id='B'))
        short = dataclasses.replace(record, completed_s=10.55)
        with patch.object(gate, 'timed_health_bounds') as infer:
            for completion, now in ((record,10.76), (changed,10.62), (short,10.62)):
                self.assertIsNone(gate.finalize(ticket, completion, now).bounds)
        infer.assert_not_called()

    def test_unresolvable_slope_is_capture_error(self):
        ticket, record = capstone.fixtures()
        data = dataclasses.replace(record.capture.data,
                           samples=tuple((t,3) for t,_ in record.capture.data.samples))
        record = dataclasses.replace(record, capture=dataclasses.replace(record.capture, data=data))
        self.assertEqual(gate.finalize(ticket, record, 10.62).status, 'CAPTURE_REJECTED')


class CapstoneTests(unittest.TestCase):
    def test_seven_component_and_completion_outcomes(self):
        self.assertEqual([r.status for r in capstone.run()],
                         ['PASS','FAIL','UNCERTAIN','DEADLINE_REJECTED',
                          'IDENTITY_REJECTED','CAPTURE_REJECTED','DEADLINE_REJECTED'])

    def test_accepted_bounds_contain_truth(self):
        for result, esr in zip(capstone.run(), (.5,1.04,1)):
            self.assertLessEqual(result.bounds.c_low, .04)
            self.assertGreaterEqual(result.bounds.c_high, .04)
            self.assertLessEqual(result.bounds.r_low, esr)
            self.assertGreaterEqual(result.bounds.r_high, esr)

    def test_rejected_results_never_publish_component_bounds(self):
        self.assertTrue(all(r.bounds is None for r in capstone.run()[3:]))


if __name__ == '__main__':
    unittest.main()
