"""CW: fresh clock reads and pre-acquisition confirmation cleanup."""

import math
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'EE_Mentorship'/
                     '08_Robotics_Autonomous_Driving_and_Control'))
from resample_edge_clock_reader import SampledClock
from resample_edge_start_confirmation import confirm_start
from resample_edge_sampled_drain import drain_sampled
from dispatch_edge_bounded_dispatcher import BoundedDispatcher
from completion_edge_health_capstone import fixtures
import resample_edge_health_capstone as capstone


def scripted(*readings):
    reader = Mock(side_effect=readings)
    return SampledClock(reader), reader


class ClockTests(unittest.TestCase):
    def test_each_sample_reads_once_and_allows_equal_times(self):
        clock, reader = scripted(10.5,10.5,10.6)
        self.assertEqual([clock.sample() for _ in range(3)],[10.5,10.5,10.6])
        self.assertEqual(reader.call_count,3)
        self.assertEqual(clock.last_s,10.6)

    def test_backwards_or_nonfinite_sample_preserves_last(self):
        for invalid in (10.4,math.nan,math.inf,-1):
            clock, _ = scripted(10.5,invalid)
            clock.sample()
            with self.assertRaises(ValueError):
                clock.sample()
            self.assertEqual(clock.last_s,10.5)

    def test_reader_exception_propagates_without_inventing_time(self):
        clock = SampledClock(Mock(side_effect=OSError('clock failed')))
        with self.assertRaises(OSError):
            clock.sample()
        self.assertIsNone(clock.last_s)

    def test_noncallable_reader_rejected(self):
        with self.assertRaises(ValueError):
            SampledClock(10.5)


class ConfirmationTests(unittest.TestCase):
    def setUp(self):
        self.dispatcher = BoundedDispatcher(1,1)
        self.ticket, self.record = fixtures()
        self.handle = self.dispatcher.submit(self.ticket)

    def test_pending_request_cannot_confirm(self):
        self.assertEqual(confirm_start(self.dispatcher,self.handle,10.52),'REQUEST_REJECTED')
        self.assertEqual(self.dispatcher.queued,1)

    def test_inclusive_latest_start_boundary_is_read_only(self):
        self.dispatcher.start_next(10.52)
        self.assertEqual(confirm_start(self.dispatcher,self.handle,10.65),'READY')
        self.assertEqual(confirm_start(self.dispatcher,self.handle,10.650001),'CONFIRM_DEADLINE_REJECTED')
        self.assertIs(self.dispatcher.running_ticket(self.handle),self.ticket)

    def test_confirmation_after_deadline_does_not_auto_mutate(self):
        self.dispatcher.start_next(10.52)
        for now in (10.7,10.4,math.nan):
            self.assertEqual(confirm_start(self.dispatcher,self.handle,now),'CONFIRM_DEADLINE_REJECTED')
        self.dispatcher.cancel(self.handle)
        self.assertEqual(confirm_start(self.dispatcher,self.handle,10.52),'REQUEST_REJECTED')


class DrainTests(unittest.TestCase):
    def setUp(self):
        self.dispatcher = BoundedDispatcher(1,3)
        self.ticket, self.record = fixtures()

    def test_expiry_between_dequeue_and_confirmation_cancels_reclaims(self):
        self.dispatcher.submit(self.ticket)
        clock, reader = scripted(10.52,10.7)
        result = drain_sampled(self.dispatcher,clock)
        self.assertEqual((result.status,result.rejected,result.last_rejection),
                         ('EMPTY',1,'CONFIRM_DEADLINE_REJECTED'))
        self.assertIsNone(result.handle)
        self.assertEqual(reader.call_count,2)
        self.assertEqual(self.dispatcher.submit(self.ticket).generation,2)

    def test_second_clock_failure_reclaims_running_slot(self):
        self.dispatcher.submit(self.ticket)
        clock, _ = scripted(10.52,OSError('clock failed'))
        with self.assertRaises(OSError):
            drain_sampled(self.dispatcher,clock)
        self.assertEqual(self.dispatcher.submit(self.ticket).generation,2)

    def test_clock_rollback_after_dequeue_reclaims_running_slot(self):
        self.dispatcher.submit(self.ticket)
        clock, _ = scripted(10.52,10.51)
        with self.assertRaises(ValueError):
            drain_sampled(self.dispatcher,clock)
        self.assertEqual(self.dispatcher.submit(self.ticket).generation,2)

    def test_first_clock_failure_keeps_pending_queue(self):
        self.dispatcher.submit(self.ticket)
        clock, _ = scripted(OSError('clock failed'))
        with self.assertRaises(OSError):
            drain_sampled(self.dispatcher,clock)
        self.assertEqual(self.dispatcher.queued,1)

    def test_every_entry_gets_fresh_time_then_ready_gets_confirmation(self):
        for _ in range(2):
            old = self.dispatcher.submit(self.ticket)
            self.dispatcher.cancel(old)
        handle = self.dispatcher.submit(self.ticket)
        clock, reader = scripted(10.51,10.6,10.64,10.65)
        result = drain_sampled(self.dispatcher,clock,budget=3)
        self.assertEqual((result.status,result.consumed,result.rejected),('READY',3,2))
        self.assertEqual(result.handle,handle)
        self.assertEqual(result.started_s,10.65)
        self.assertEqual(reader.call_count,4)

    def test_budget_exhaustion_keeps_next_entry_without_reading_it(self):
        old = self.dispatcher.submit(self.ticket)
        self.dispatcher.cancel(old)
        handle = self.dispatcher.submit(self.ticket)
        clock, reader = scripted(10.52)
        result = drain_sampled(self.dispatcher,clock,budget=1)
        self.assertEqual(result.status,'BUDGET_EXHAUSTED')
        self.assertEqual(reader.call_count,1)
        self.assertEqual(self.dispatcher.start_next(10.53).handle,handle)

    def test_empty_queue_and_invalid_budget_never_read_clock(self):
        clock, reader = scripted()
        self.assertEqual(drain_sampled(self.dispatcher,clock).status,'EMPTY')
        for budget in (0,17,True,1.5):
            with self.assertRaises(ValueError):
                drain_sampled(self.dispatcher,clock,budget=budget)
        reader.assert_not_called()

    def test_ready_confirmation_still_requires_cr_completion_checks(self):
        self.dispatcher.submit(self.ticket)
        clock, _ = scripted(10.5,10.5)
        result = drain_sampled(self.dispatcher,clock)
        self.assertEqual(result.status,'READY')
        self.assertEqual(self.dispatcher.complete(result.handle,self.record,10.76).status,'DEADLINE_REJECTED')


class CapstoneTests(unittest.TestCase):
    def test_blocked_processing_delay_and_three_health_outcomes(self):
        demo = capstone.run()
        self.assertEqual(demo.blocked_reason,'CONFIRM_DEADLINE_REJECTED')
        self.assertEqual(demo.statuses,('PASS','FAIL','UNCERTAIN'))
        self.assertEqual(demo.confirmed_starts,(10.83,11.03,11.23))

    def test_blocked_confirmation_never_acquires_pulse(self):
        with patch.object(capstone,'generate_timed',wraps=capstone.generate_timed) as acquire:
            capstone.run()
        self.assertEqual(acquire.call_count,3)

    def test_capture_timestamps_equal_confirmed_start_times(self):
        with patch.object(capstone,'CompletedPulse',wraps=capstone.CompletedPulse) as record:
            demo = capstone.run()
        self.assertEqual(tuple(call.args[1] for call in record.call_args_list),demo.confirmed_starts)


if __name__ == '__main__':
    unittest.main()
