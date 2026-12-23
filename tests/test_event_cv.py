"""CV: event-order rejection and finite queue cleanup budgets."""

import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'EE_Mentorship'/
                     '08_Robotics_Autonomous_Driving_and_Control'))
from event_edge_monotonic_timeline import EventTimeline
from event_edge_budgeted_drain import drain_ready
from event_edge_guarded_dispatcher import GuardedDispatcher
from dispatch_edge_bounded_dispatcher import BoundedDispatcher
from completion_edge_health_capstone import fixtures
import event_edge_timeline_health_capstone as capstone


class TimelineTests(unittest.TestCase):
    def test_first_equal_and_increasing_times(self):
        timeline = EventTimeline()
        self.assertIsNone(timeline.last_s)
        for now in (0,10.5,10.5,10.6):
            timeline.observe(now)
            self.assertEqual(timeline.last_s,now)

    def test_backward_time_does_not_overwrite_last(self):
        timeline = EventTimeline()
        timeline.observe(10.6)
        with self.assertRaises(ValueError):
            timeline.observe(10.5)
        self.assertEqual(timeline.last_s,10.6)

    def test_invalid_domain_does_not_initialize_clock(self):
        timeline = EventTimeline()
        for now in (-1,math.nan,math.inf,1e9+1):
            with self.assertRaises(ValueError):
                timeline.observe(now)
        self.assertIsNone(timeline.last_s)


def stale_prefix(count=2):
    dispatcher = BoundedDispatcher(1,count+1)
    ticket, _ = fixtures()
    for _ in range(count):
        handle = dispatcher.submit(ticket)
        dispatcher.cancel(handle)
    ready = dispatcher.submit(ticket)
    return dispatcher, ready


class DrainTests(unittest.TestCase):
    def test_exact_budget_then_continuation_preserves_ready_handle(self):
        dispatcher, ready = stale_prefix()
        first = drain_ready(dispatcher,10.52,budget=1)
        self.assertEqual((first.status,first.consumed,first.rejected),('BUDGET_EXHAUSTED',1,1))
        self.assertEqual(dispatcher.queued,2)
        second = drain_ready(dispatcher,10.52,budget=2)
        self.assertEqual((second.status,second.consumed,second.rejected),('READY',2,1))
        self.assertEqual(second.handle,ready)

    def test_empty_queue_consumes_zero_budget(self):
        result = drain_ready(BoundedDispatcher(),10.52)
        self.assertEqual((result.status,result.consumed,result.rejected),('EMPTY',0,0))

    def test_all_expired_entries_reclaimed_with_bounded_counts(self):
        dispatcher = BoundedDispatcher(2,2)
        ticket, _ = fixtures()
        dispatcher.submit(ticket); dispatcher.submit(ticket)
        result = drain_ready(dispatcher,10.7,budget=2)
        self.assertEqual((result.status,result.consumed,result.rejected),('EMPTY',2,2))
        self.assertEqual(dispatcher.queued,0)
        dispatcher.submit(ticket); dispatcher.submit(ticket)

    def test_invalid_budget_or_time_does_not_consume(self):
        dispatcher, _ = stale_prefix()
        for budget in (0,17,True,1.5):
            with self.assertRaises(ValueError):
                drain_ready(dispatcher,10.52,budget=budget)
        with self.assertRaises(ValueError):
            drain_ready(dispatcher,math.nan)
        self.assertEqual(dispatcher.queued,3)

    def test_ready_stops_after_one_acquisition_even_with_large_budget(self):
        dispatcher = BoundedDispatcher(2,2)
        ticket, _ = fixtures()
        first, second = dispatcher.submit(ticket), dispatcher.submit(ticket)
        result = drain_ready(dispatcher,10.52,budget=16)
        self.assertEqual(result.handle,first)
        self.assertEqual(result.consumed,1)
        self.assertEqual(dispatcher.queued,1)
        self.assertEqual(drain_ready(dispatcher,10.52).handle,second)


class GuardTests(unittest.TestCase):
    def setUp(self):
        self.dispatcher = GuardedDispatcher(1,2)
        self.ticket, self.record = fixtures()
        self.handle = self.dispatcher.submit(self.ticket,10.5)

    def test_backward_cancel_does_not_mutate_request(self):
        with patch.object(self.dispatcher._dispatcher,'cancel') as cancel:
            with self.assertRaises(ValueError):
                self.dispatcher.cancel(self.handle,10.4)
        cancel.assert_not_called()
        self.assertEqual(self.dispatcher.next_ready(10.52).handle,self.handle)

    def test_backward_drain_does_not_dequeue(self):
        with self.assertRaises(ValueError):
            self.dispatcher.next_ready(10.4)
        self.assertEqual(self.dispatcher.queued,1)
        self.assertEqual(self.dispatcher.last_s,10.5)

    def test_backward_completion_does_not_consume_running_request(self):
        self.dispatcher.next_ready(10.52)
        with patch.object(self.dispatcher._dispatcher,'complete',wraps=self.dispatcher._dispatcher.complete) as complete:
            with self.assertRaises(ValueError):
                self.dispatcher.complete(self.handle,self.record,10.51)
            self.assertEqual(self.dispatcher.complete(self.handle,self.record,10.62).status,'PASS')
        self.assertEqual(complete.call_count,1)

    def test_failed_capacity_attempt_advances_timeline_without_rollback(self):
        with self.assertRaises(ValueError):
            self.dispatcher.submit(self.ticket,10.55)
        self.assertEqual(self.dispatcher.last_s,10.55)
        self.assertEqual(self.dispatcher.queued,1)
        with self.assertRaises(ValueError):
            self.dispatcher.next_ready(10.54)
        self.assertEqual(self.dispatcher.next_ready(10.56).handle,self.handle)

    def test_ticket_from_future_and_bad_budget_do_not_change_clock(self):
        dispatcher = GuardedDispatcher()
        with self.assertRaises(ValueError):
            dispatcher.submit(self.ticket,10.4)
        self.assertIsNone(dispatcher.last_s)
        with self.assertRaises(ValueError):
            self.dispatcher.next_ready(10.6,budget=0)
        self.assertIsNone(dispatcher.last_s)

    def test_equal_event_times_permit_cancelled_queue_cleanup(self):
        self.dispatcher.cancel(self.handle,10.5)
        result = self.dispatcher.next_ready(10.5)
        self.assertEqual((result.status,result.rejected),('EMPTY',1))
        self.assertEqual(self.dispatcher.last_s,10.5)


class CapstoneTests(unittest.TestCase):
    def test_chronological_health_and_finite_drain_counts(self):
        demo = capstone.run()
        self.assertEqual(demo.statuses,('PASS','FAIL','UNCERTAIN'))
        self.assertEqual(demo.drain_counts,(1,2,1,1))
        self.assertTrue(demo.rollback_rejected)

    def test_only_three_pulse_acquisitions(self):
        with patch.object(capstone,'generate_timed',wraps=capstone.generate_timed) as acquire:
            capstone.run()
        self.assertEqual(acquire.call_count,3)

    def test_capture_start_and_completion_times_increase_across_runs(self):
        with patch.object(capstone,'CompletedPulse',wraps=capstone.CompletedPulse) as record:
            capstone.run()
        starts = [call.args[1] for call in record.call_args_list]
        ends = [call.args[2] for call in record.call_args_list]
        self.assertTrue(all(right>left for left,right in zip(starts,starts[1:])))
        self.assertTrue(all(end<start for end,start in zip(ends,starts[1:])))


if __name__ == '__main__':
    unittest.main()
