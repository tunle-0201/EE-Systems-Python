"""CS: finite owner-scoped requests, transitions and consumed completions."""

import dataclasses
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                       "08_Robotics_Autonomous_Driving_and_Control"))
from lifecycle_edge_bounded_requests import RequestTable, RequestHandle
from lifecycle_edge_request_transitions import transition
import lifecycle_edge_completion_owner as lifecycle
import lifecycle_edge_cancel_health_capstone as capstone
from completion_edge_health_capstone import fixtures
from completion_edge_result_gate import CompletedHealth


class TableTests(unittest.TestCase):
    def test_monotonic_ids_and_ticket_lookup(self):
        ticket, _ = fixtures()
        table = RequestTable(2)
        first, second = table.add(ticket), table.add(ticket)
        self.assertEqual((first.sequence,second.sequence), (1,2))
        self.assertIs(table.get(first), ticket)

    def test_full_table_rejects_without_eviction(self):
        ticket, _ = fixtures()
        table = RequestTable(1)
        handle = table.add(ticket)
        with self.assertRaises(ValueError):
            table.add(ticket)
        self.assertIs(table.get(handle), ticket)

    def test_foreign_unknown_and_malformed_handles_rejected(self):
        ticket, _ = fixtures()
        left, right = RequestTable(), RequestTable()
        handle = left.add(ticket)
        for invalid in (handle, 1, RequestHandle(object(),1)):
            with self.assertRaises(ValueError):
                right.get(invalid)
        with self.assertRaises(ValueError):
            left.get(dataclasses.replace(handle, sequence=2))
        with self.assertRaises(ValueError):
            left.get(dataclasses.replace(handle, sequence=True))

    def test_capacity_and_ticket_type_guards(self):
        for capacity in (0,17,True,2.5):
            with self.assertRaises(ValueError):
                RequestTable(capacity)
        with self.assertRaises(ValueError):
            RequestTable().add(None)


class TransitionTests(unittest.TestCase):
    def test_exhaustive_state_event_matrix(self):
        expected = {('PENDING','start'):'RUNNING', ('PENDING','cancel'):'CANCELLED',
                    ('RUNNING','cancel'):'CANCELLED', ('RUNNING','finish'):'FINALIZING',
                    ('FINALIZING','success'):'DONE', ('FINALIZING','error'):'FAILED'}
        for state in ('PENDING','RUNNING','FINALIZING','DONE','CANCELLED','FAILED'):
            for event in ('start','cancel','finish','success','error'):
                if (state,event) in expected:
                    self.assertEqual(transition(state,event), expected[state,event])
                else:
                    with self.assertRaises(ValueError):
                        transition(state,event)

    def test_invalid_event_types_rejected(self):
        for state, event in (('UNKNOWN','start'), ('PENDING','unknown'), ([], 'start')):
            with self.assertRaises(ValueError):
                transition(state,event)


class OwnerTests(unittest.TestCase):
    def setUp(self):
        self.ticket, self.record = fixtures()
        self.owner = lifecycle.CompletionOwner()
        self.handle = self.owner.issue(self.ticket)

    def test_success_consumes_request_and_duplicate_never_infers_again(self):
        self.owner.start(self.handle)
        with patch.object(lifecycle,'finalize',wraps=lifecycle.finalize) as infer:
            first = self.owner.finish(self.handle,self.record,10.62)
            duplicate = self.owner.finish(self.handle,self.record,10.62)
        self.assertEqual(first.status,'PASS')
        self.assertEqual(duplicate.status,'REQUEST_REJECTED')
        self.assertIsNone(duplicate.bounds)
        self.assertEqual(infer.call_count,1)
        self.assertEqual(self.owner.state(self.handle),'DONE')

    def test_pending_and_unknown_completions_do_not_infer(self):
        with patch.object(lifecycle,'finalize') as infer:
            self.assertEqual(self.owner.finish(self.handle,self.record,10.62).status,'REQUEST_REJECTED')
            self.assertEqual(self.owner.finish(None,self.record,10.62).status,'REQUEST_REJECTED')
        infer.assert_not_called()

    def test_cancellation_before_or_after_start_blocks_completion(self):
        for start in (False, True):
            owner = lifecycle.CompletionOwner()
            handle = owner.issue(self.ticket)
            if start:
                owner.start(handle)
            owner.cancel(handle)
            with patch.object(lifecycle,'finalize') as infer:
                self.assertEqual(owner.finish(handle,self.record,10.62).status,'REQUEST_REJECTED')
            infer.assert_not_called()
            self.assertEqual(owner.state(handle),'CANCELLED')

    def test_terminal_cancelled_request_cannot_restart(self):
        self.owner.cancel(self.handle)
        for operation in (self.owner.start, self.owner.cancel):
            with self.assertRaises(ValueError):
                operation(self.handle)
        self.assertEqual(self.owner.state(self.handle),'CANCELLED')

    def test_deadline_rejection_is_still_consumed(self):
        self.owner.start(self.handle)
        self.assertEqual(self.owner.finish(self.handle,self.record,10.76).status,'DEADLINE_REJECTED')
        self.assertEqual(self.owner.finish(self.handle,self.record,10.62).status,'REQUEST_REJECTED')
        self.assertEqual(self.owner.state(self.handle),'DONE')

    def test_analysis_exception_marks_failed_and_cannot_retry(self):
        self.owner.start(self.handle)
        with patch.object(lifecycle,'finalize',side_effect=RuntimeError('backend error')) as infer:
            with self.assertRaises(RuntimeError):
                self.owner.finish(self.handle,self.record,10.62)
            self.assertEqual(self.owner.finish(self.handle,self.record,10.62).status,'REQUEST_REJECTED')
        self.assertEqual(infer.call_count,1)
        self.assertEqual(self.owner.state(self.handle),'FAILED')

    def test_base_exception_cleanup_preserves_terminal_state(self):
        class Abort(BaseException):
            pass
        self.owner.start(self.handle)
        with patch.object(lifecycle,'finalize',side_effect=Abort):
            with self.assertRaises(Abort):
                self.owner.finish(self.handle,self.record,10.62)
        self.assertEqual(self.owner.state(self.handle),'FAILED')

    def test_reentrant_finish_sees_finalizing_state(self):
        self.owner.start(self.handle)
        def analyze(*args):
            self.assertEqual(self.owner.state(self.handle),'FINALIZING')
            result = self.owner.finish(self.handle,self.record,10.62)
            self.assertEqual(result.status,'REQUEST_REJECTED')
            return CompletedHealth(None,'CAPTURE_REJECTED')
        with patch.object(lifecycle,'finalize',side_effect=analyze) as infer:
            self.owner.finish(self.handle,self.record,10.62)
        self.assertEqual(infer.call_count,1)

    def test_retired_entries_do_not_free_capacity_or_reuse_handle(self):
        owner = lifecycle.CompletionOwner(1)
        handle = owner.issue(self.ticket)
        owner.cancel(handle)
        with self.assertRaises(ValueError):
            owner.issue(self.ticket)
        self.assertEqual(owner.state(handle),'CANCELLED')


class CapstoneTests(unittest.TestCase):
    def test_eight_ordered_outcomes(self):
        self.assertEqual([r.status for r in capstone.run()],
            ['PASS','REQUEST_REJECTED','FAIL','UNCERTAIN','REQUEST_REJECTED',
             'REQUEST_REJECTED','DEADLINE_REJECTED','REQUEST_REJECTED'])

    def test_only_four_completions_enter_cr_analysis(self):
        with patch.object(lifecycle,'finalize',wraps=lifecycle.finalize) as infer:
            capstone.run()
        self.assertEqual(infer.call_count,4)

    def test_rejected_requests_have_no_stale_component_bounds(self):
        self.assertTrue(all(r.bounds is None for r in capstone.run() if r.status=='REQUEST_REJECTED'))


if __name__ == '__main__':
    unittest.main()
