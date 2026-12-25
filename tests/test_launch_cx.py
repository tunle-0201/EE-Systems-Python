"""CX: reserved latency and observed start/publication constraints."""

import dataclasses
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'EE_Mentorship'/
                     '08_Robotics_Autonomous_Driving_and_Control'))
from launch_edge_latency_budget import LaunchBudget
import launch_edge_reserved_confirmation as reserve
from launch_edge_actual_start_gate import complete_launch
from dispatch_edge_bounded_dispatcher import BoundedDispatcher
from completion_edge_health_capstone import fixtures
from completion_edge_capture_record import CompletedPulse
import launch_edge_health_capstone as capstone


def running():
    ticket, record = fixtures()
    dispatcher = BoundedDispatcher(1,1)
    handle = dispatcher.submit(ticket)
    dispatcher.start_next(10.52)
    return dispatcher, handle, ticket, record


class BudgetTests(unittest.TestCase):
    def test_default_and_zero_delay_reservation(self):
        self.assertAlmostEqual(LaunchBudget().reserved_s,.13)
        self.assertEqual(LaunchBudget(0,0).reserved_s,.1)

    def test_invalid_delay_bounds_rejected(self):
        for command, processing in ((-1,0),(0,-1),(.051,0),(0,.051),(math.nan,0),(0,math.inf)):
            with self.assertRaises(ValueError):
                LaunchBudget(command,processing)

    def test_reservation_grows_with_both_budgets(self):
        self.assertLess(LaunchBudget(0,0).reserved_s,LaunchBudget(.01,0).reserved_s)
        self.assertLess(LaunchBudget(.01,0).reserved_s,LaunchBudget(.01,.02).reserved_s)


class ReservationTests(unittest.TestCase):
    def test_headroom_boundary_and_no_mutation(self):
        dispatcher, handle, ticket, _ = running()
        self.assertEqual(reserve.reserve_launch(dispatcher,handle,10.62).status,'READY')
        result = reserve.reserve_launch(dispatcher,handle,10.620001)
        self.assertEqual(result.status,'LAUNCH_HEADROOM_REJECTED')
        self.assertIsNone(result.permit)
        self.assertIs(dispatcher.running_ticket(handle),ticket)

    def test_cq_rechecked_at_latest_possible_actual_start(self):
        dispatcher, handle, _, _ = running()
        with patch.object(reserve,'authorize',wraps=reserve.authorize) as authorize:
            result = reserve.reserve_launch(dispatcher,handle,10.6)
        self.assertEqual(result.status,'READY')
        self.assertEqual(authorize.call_args.args[3],10.6+.02)

    def test_zero_command_budget_can_fit_when_default_cannot(self):
        dispatcher, handle, _, _ = running()
        self.assertEqual(reserve.reserve_launch(dispatcher,handle,10.64).status,'LAUNCH_HEADROOM_REJECTED')
        self.assertEqual(reserve.reserve_launch(dispatcher,handle,10.64,LaunchBudget(0,0)).status,'READY')

    def test_stale_generation_and_invalid_budget_rejected(self):
        dispatcher, handle, _, _ = running()
        with self.assertRaises(ValueError):
            reserve.reserve_launch(dispatcher,handle,10.6,None)
        with self.assertRaises(ValueError):
            reserve.LaunchPermit(handle,math.nan,LaunchBudget())
        dispatcher.cancel(handle)
        self.assertEqual(reserve.reserve_launch(dispatcher,handle,10.6).status,'REQUEST_REJECTED')


class ActualStartTests(unittest.TestCase):
    def setUp(self):
        self.dispatcher, self.handle, self.ticket, self.base = running()
        self.permit = reserve.reserve_launch(self.dispatcher,self.handle,10.6).permit

    def record_at(self, start):
        return CompletedPulse(self.ticket.identity,start,start+.1,self.base.capture)

    def test_latest_actual_start_and_processing_boundary_accepted(self):
        record = self.record_at(self.permit.latest_start_s)
        result = complete_launch(self.dispatcher,self.permit,record,record.completed_s+.01)
        self.assertEqual(result.status,'PASS')

    def test_start_before_confirmation_and_after_bound_rejected(self):
        for start in (10.59,self.permit.latest_start_s+.001):
            dispatcher, handle, _, _ = running()
            permit = reserve.reserve_launch(dispatcher,handle,10.6).permit
            result = complete_launch(dispatcher,permit,self.record_at(start),start+.105)
            self.assertEqual(result.status,'LAUNCH_BUDGET_REJECTED')
            self.assertIsNone(result.bounds)

    def test_processing_bound_enforced_even_with_unused_command_slack(self):
        record = self.record_at(self.permit.confirmed_s)
        published = record.completed_s+.015
        self.assertLess(published,self.permit.latest_publish_s)
        self.assertEqual(complete_launch(self.dispatcher,self.permit,record,published).status,
                         'LAUNCH_BUDGET_REJECTED')

    def test_publication_before_completion_or_nonfinite_rejected(self):
        for published in (10.65,math.nan,math.inf):
            dispatcher, handle, _, _ = running()
            permit = reserve.reserve_launch(dispatcher,handle,10.6).permit
            result = complete_launch(dispatcher,permit,self.record_at(10.61),published)
            self.assertEqual(result.status,'LAUNCH_BUDGET_REJECTED')

    def test_timing_rejection_reclaims_without_inference(self):
        record = self.record_at(self.permit.latest_start_s+.001)
        with patch.object(self.dispatcher,'complete') as infer:
            complete_launch(self.dispatcher,self.permit,record,record.completed_s+.005)
        infer.assert_not_called()
        self.assertEqual(self.dispatcher.submit(self.ticket).generation,2)

    def test_stale_permit_cannot_cancel_reused_generation(self):
        self.dispatcher.cancel(self.handle)
        new = self.dispatcher.submit(self.ticket)
        self.dispatcher.start_next(10.6)
        result = complete_launch(self.dispatcher,self.permit,self.record_at(10.61),10.715)
        self.assertEqual(result.status,'REQUEST_REJECTED')
        self.assertIs(self.dispatcher.running_ticket(new),self.ticket)

    def test_valid_launch_still_requires_cr_identity_check(self):
        record = self.record_at(10.61)
        record = dataclasses.replace(record,identity=dataclasses.replace(record.identity,sensor_id='other'))
        self.assertEqual(complete_launch(self.dispatcher,self.permit,record,record.completed_s+.005).status,
                         'IDENTITY_REJECTED')

    def test_duplicate_success_cannot_publish_again(self):
        record = self.record_at(10.61)
        first = complete_launch(self.dispatcher,self.permit,record,record.completed_s+.005)
        duplicate = complete_launch(self.dispatcher,self.permit,record,record.completed_s+.005)
        self.assertEqual((first.status,duplicate.status),('PASS','REQUEST_REJECTED'))


class CapstoneTests(unittest.TestCase):
    def test_six_component_and_latency_outcomes(self):
        self.assertEqual(capstone.run(),('PASS','FAIL','UNCERTAIN','LAUNCH_BUDGET_REJECTED',
                                         'LAUNCH_BUDGET_REJECTED','LAUNCH_HEADROOM_REJECTED'))

    def test_no_headroom_case_generates_no_pulse(self):
        with patch.object(capstone,'generate_timed',wraps=capstone.generate_timed) as acquire:
            capstone.run()
        self.assertEqual(acquire.call_count,5)

    def test_only_valid_observed_timing_reaches_component_inference(self):
        import recycle_edge_generation_completion as completion
        with patch.object(completion,'finalize',wraps=completion.finalize) as infer:
            capstone.run()
        self.assertEqual(infer.call_count,3)


if __name__ == '__main__':
    unittest.main()
