"""CU: finite pending queue, start admission and terminal resource cleanup."""

import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'EE_Mentorship'/
                     '08_Robotics_Autonomous_Driving_and_Control'))
from dispatch_edge_rejecting_fifo import RejectingFIFO
from dispatch_edge_start_admission import can_start
from dispatch_edge_bounded_dispatcher import BoundedDispatcher
from recycle_edge_generation_pool import GenerationHandle
from recycle_edge_terminal_reclamation import ReusableOwner
from completion_edge_health_capstone import fixtures
import dispatch_edge_health_capstone as capstone


class FIFOTests(unittest.TestCase):
    def test_fifo_and_full_rejection_preserve_existing_order(self):
        fifo = RejectingFIFO(2)
        handles = [GenerationHandle(object(),0,i) for i in (1,2,3)]
        fifo.push(handles[0]); fifo.push(handles[1])
        with self.assertRaises(ValueError):
            fifo.push(handles[2])
        self.assertEqual(len(fifo),2)
        self.assertEqual((fifo.pop(),fifo.pop()),tuple(handles[:2]))

    def test_empty_pop_and_invalid_inputs(self):
        for capacity in (0,17,True,1.5):
            with self.assertRaises(ValueError):
                RejectingFIFO(capacity)
        fifo = RejectingFIFO(1)
        for operation in (fifo.pop, lambda:fifo.push(None)):
            with self.assertRaises(ValueError):
                operation()
        self.assertEqual(len(fifo),0)


class AdmissionTests(unittest.TestCase):
    def setUp(self):
        self.owner = ReusableOwner(1)
        self.handle = self.owner.issue(fixtures()[0])

    def test_latest_start_boundary_covers_full_capture(self):
        self.assertEqual(can_start(self.owner,self.handle,10.65),'READY')
        self.assertEqual(can_start(self.owner,self.handle,10.650001),'START_DEADLINE_REJECTED')
        self.assertEqual(self.owner.state(self.handle),'PENDING')

    def test_invalid_clock_or_start_before_issue_rejected(self):
        for now in (10.4,math.nan,math.inf):
            self.assertEqual(can_start(self.owner,self.handle,now),'START_DEADLINE_REJECTED')

    def test_running_cancelled_and_stale_entries_rejected(self):
        self.owner.start(self.handle)
        self.assertEqual(can_start(self.owner,self.handle,10.52),'QUEUE_ENTRY_REJECTED')
        self.owner.cancel(self.handle)
        self.assertEqual(can_start(self.owner,self.handle,10.52),'QUEUE_ENTRY_REJECTED')
        self.owner.retire(self.handle)
        self.assertEqual(can_start(self.owner,self.handle,10.52),'QUEUE_ENTRY_REJECTED')


class DispatcherTests(unittest.TestCase):
    def test_full_queue_rejection_does_not_allocate_or_burn_generation(self):
        dispatcher = BoundedDispatcher(1,1)
        ticket, record = fixtures()
        first = dispatcher.submit(ticket)
        with self.assertRaises(ValueError):
            dispatcher.submit(ticket)
        self.assertEqual(dispatcher.queued,1)
        self.assertEqual(dispatcher.start_next(10.5).handle,first)
        dispatcher.complete(first,record,10.62)
        self.assertEqual(dispatcher.submit(ticket).generation,2)

    def test_slot_exhaustion_leaves_fifo_unchanged(self):
        dispatcher = BoundedDispatcher(1,2)
        ticket, _ = fixtures()
        first = dispatcher.submit(ticket)
        self.assertEqual(dispatcher.start_next(10.5).handle,first)
        with self.assertRaises(ValueError):
            dispatcher.submit(ticket)
        self.assertEqual(dispatcher.queued,0)

    def test_expired_pending_request_reclaimed_before_acquisition(self):
        dispatcher = BoundedDispatcher(1,1)
        ticket, _ = fixtures()
        dispatcher.submit(ticket)
        result = dispatcher.start_next(10.7)
        self.assertEqual(result.status,'START_DEADLINE_REJECTED')
        self.assertIsNone(result.handle)
        self.assertEqual(dispatcher.queued,0)
        self.assertEqual(dispatcher.submit(ticket).generation,2)

    def test_old_cancelled_entry_cannot_modify_reused_slot(self):
        dispatcher = BoundedDispatcher(1,2)
        ticket, _ = fixtures()
        old = dispatcher.submit(ticket)
        dispatcher.cancel(old)
        new = dispatcher.submit(ticket)
        self.assertEqual(dispatcher.start_next(10.52).status,'QUEUE_ENTRY_REJECTED')
        self.assertEqual(dispatcher.start_next(10.52).handle,new)

    def test_cancelled_entry_keeps_queue_capacity_until_dequeued(self):
        dispatcher = BoundedDispatcher(1,1)
        ticket, _ = fixtures()
        handle = dispatcher.submit(ticket)
        dispatcher.cancel(handle)
        with self.assertRaises(ValueError):
            dispatcher.submit(ticket)
        self.assertEqual(dispatcher.start_next(10.52).status,'QUEUE_ENTRY_REJECTED')
        self.assertEqual(dispatcher.submit(ticket).generation,2)

    def test_invalid_dequeue_time_does_not_consume_entry(self):
        dispatcher = BoundedDispatcher(1,1)
        handle = dispatcher.submit(fixtures()[0])
        with self.assertRaises(ValueError):
            dispatcher.start_next(math.nan)
        self.assertEqual(dispatcher.queued,1)
        self.assertEqual(dispatcher.start_next(10.52).handle,handle)

    def test_empty_dispatch_does_not_allocate(self):
        dispatcher = BoundedDispatcher(1,1)
        self.assertEqual(dispatcher.start_next(10.52).status,'EMPTY')
        self.assertEqual(dispatcher.submit(fixtures()[0]).generation,1)

    def test_completion_exception_reclaims_failed_slot(self):
        dispatcher = BoundedDispatcher(1,1)
        ticket, record = fixtures()
        handle = dispatcher.submit(ticket)
        dispatcher.start_next(10.5)
        with patch('recycle_edge_generation_completion.finalize',side_effect=RuntimeError('failure')):
            with self.assertRaises(RuntimeError):
                dispatcher.complete(handle,record,10.62)
        self.assertEqual(dispatcher.submit(ticket).generation,2)

    def test_duplicate_finish_does_not_reclaim_new_pending_generation(self):
        dispatcher = BoundedDispatcher(1,1)
        ticket, record = fixtures()
        old = dispatcher.submit(ticket)
        dispatcher.start_next(10.5)
        self.assertEqual(dispatcher.complete(old,record,10.62).status,'PASS')
        new = dispatcher.submit(ticket)
        self.assertEqual(dispatcher.complete(old,record,10.62).status,'REQUEST_REJECTED')
        self.assertEqual(dispatcher.start_next(10.52).handle,new)

    def test_repeated_rejected_starts_do_not_leak_slots(self):
        dispatcher = BoundedDispatcher(1,1)
        ticket, _ = fixtures()
        for generation in range(1,51):
            self.assertEqual(dispatcher.submit(ticket).generation,generation)
            self.assertEqual(dispatcher.start_next(10.7).status,'START_DEADLINE_REJECTED')
            self.assertEqual(dispatcher.queued,0)


class CapstoneTests(unittest.TestCase):
    def test_six_health_and_dispatch_outcomes(self):
        self.assertEqual(capstone.run(),('PASS','FAIL','UNCERTAIN','START_DEADLINE_REJECTED',
                                         'QUEUE_ENTRY_REJECTED','REQUEST_REJECTED'))

    def test_only_ready_admissions_acquire_pulse(self):
        with patch.object(capstone,'generate_timed',wraps=capstone.generate_timed) as acquire:
            capstone.run()
        self.assertEqual(acquire.call_count,3)

    def test_only_three_completions_enter_cr_inference(self):
        import recycle_edge_generation_completion as completion
        with patch.object(completion,'finalize',wraps=completion.finalize) as infer:
            capstone.run()
        self.assertEqual(infer.call_count,3)


if __name__ == '__main__':
    unittest.main()
