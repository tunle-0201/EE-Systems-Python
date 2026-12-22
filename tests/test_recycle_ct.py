"""CT: reusable bounded slots, generation exhaustion and stale completion."""

import dataclasses
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                       "08_Robotics_Autonomous_Driving_and_Control"))
from recycle_edge_generation_pool import GenerationPool, GenerationHandle
from recycle_edge_terminal_reclamation import ReusableOwner
import recycle_edge_generation_completion as completion
import recycle_edge_health_capstone as capstone
from completion_edge_health_capstone import fixtures
from completion_edge_result_gate import CompletedHealth


class PoolTests(unittest.TestCase):
    def test_reuse_same_slot_increments_generation(self):
        ticket, _ = fixtures()
        pool = GenerationPool(1)
        first = pool.allocate(ticket)
        pool.release(first)
        second = pool.allocate(ticket)
        self.assertEqual((first.slot,second.slot), (0,0))
        self.assertEqual((first.generation,second.generation), (1,2))
        with self.assertRaises(ValueError):
            pool.get(first)
        self.assertIs(pool.get(second),ticket)

    def test_full_pool_does_not_mutate_live_slot(self):
        ticket, _ = fixtures()
        pool = GenerationPool(1)
        handle = pool.allocate(ticket)
        with self.assertRaises(ValueError):
            pool.allocate(ticket)
        self.assertIs(pool.get(handle),ticket)

    def test_release_twice_and_foreign_handle_rejected(self):
        ticket, _ = fixtures()
        pool, other = GenerationPool(1), GenerationPool(1)
        handle = pool.allocate(ticket)
        with self.assertRaises(ValueError):
            other.get(handle)
        pool.release(handle)
        with self.assertRaises(ValueError):
            pool.release(handle)

    def test_generation_exhaustion_never_wraps(self):
        ticket, _ = fixtures()
        pool = GenerationPool(1,3)
        handles = []
        for generation in (1,2,3):
            handle = pool.allocate(ticket)
            self.assertEqual(handle.generation,generation)
            handles.append(handle)
            pool.release(handle)
        with self.assertRaises(ValueError):
            pool.allocate(ticket)
        for old in handles:
            with self.assertRaises(ValueError):
                pool.get(old)

    def test_exhausted_slot_skipped_when_another_slot_is_available(self):
        ticket, _ = fixtures()
        pool = GenerationPool(2,1)
        first = pool.allocate(ticket)
        pool.release(first)
        self.assertEqual(pool.allocate(ticket).slot,1)

    def test_configuration_ticket_and_handle_guards(self):
        for args in ((0,255),(17,255),(True,255),(1,0),(1,256),(1,1.5)):
            with self.assertRaises(ValueError):
                GenerationPool(*args)
        pool = GenerationPool(1)
        with self.assertRaises(ValueError):
            pool.allocate(None)
        handle = pool.allocate(fixtures()[0])
        for invalid in (None, GenerationHandle(object(),0,1),
                        dataclasses.replace(handle,slot=-1), dataclasses.replace(handle,slot=True),
                        dataclasses.replace(handle,generation=True), dataclasses.replace(handle,generation=2)):
            with self.assertRaises(ValueError):
                pool.get(invalid)


class ReclamationTests(unittest.TestCase):
    def test_nonterminal_states_cannot_be_retired(self):
        owner = ReusableOwner(1)
        handle = owner.issue(fixtures()[0])
        for event in (None,'start','finish'):
            if event:
                owner.advance(handle,event)
            with self.assertRaises(ValueError):
                owner.retire(handle)

    def test_every_terminal_state_can_be_retired(self):
        for events in (('cancel',), ('start','finish','success'), ('start','finish','error')):
            owner = ReusableOwner(1)
            handle = owner.issue(fixtures()[0])
            for event in events:
                owner.advance(handle,event)
            owner.retire(handle)
            self.assertEqual(owner.issue(fixtures()[0]).generation,2)

    def test_old_cancel_does_not_change_new_request(self):
        owner = ReusableOwner(1)
        old = owner.issue(fixtures()[0])
        owner.cancel(old)
        owner.retire(old)
        new = owner.issue(fixtures()[0])
        owner.start(new)
        with self.assertRaises(ValueError):
            owner.cancel(old)
        self.assertEqual(owner.state(new),'RUNNING')

    def test_storage_stays_bounded_across_100_reuses(self):
        owner = ReusableOwner(1)
        for generation in range(1,101):
            handle = owner.issue(fixtures()[0])
            self.assertEqual(handle.generation,generation)
            owner.cancel(handle)
            owner.retire(handle)
        self.assertEqual(len(owner._states),1)
        self.assertEqual(len(owner._pool._tickets),1)
        self.assertEqual(len(owner._pool._generations),1)
        self.assertIsNone(owner._states[0])


class CompletionTests(unittest.TestCase):
    def setUp(self):
        self.ticket, self.record = fixtures()
        self.owner = ReusableOwner(1)
        self.handle = self.owner.issue(self.ticket)
        self.owner.start(self.handle)

    def test_duplicate_completion_only_infers_once(self):
        with patch.object(completion,'finalize',wraps=completion.finalize) as infer:
            self.assertEqual(completion.finish_generation(self.owner,self.handle,self.record,10.62).status,'PASS')
            self.assertEqual(completion.finish_generation(self.owner,self.handle,self.record,10.62).status,'REQUEST_REJECTED')
        self.assertEqual(infer.call_count,1)

    def test_old_finish_after_reuse_does_not_infer_or_mutate_new_state(self):
        self.owner.cancel(self.handle)
        self.owner.retire(self.handle)
        new = self.owner.issue(self.ticket)
        self.owner.start(new)
        with patch.object(completion,'finalize') as infer:
            result = completion.finish_generation(self.owner,self.handle,self.record,10.62)
        self.assertEqual(result.status,'REQUEST_REJECTED')
        infer.assert_not_called()
        self.assertEqual(self.owner.state(new),'RUNNING')

    def test_exception_failed_slot_can_be_retired_and_reused(self):
        with patch.object(completion,'finalize',side_effect=RuntimeError('analysis failed')):
            with self.assertRaises(RuntimeError):
                completion.finish_generation(self.owner,self.handle,self.record,10.62)
        self.assertEqual(self.owner.state(self.handle),'FAILED')
        self.owner.retire(self.handle)
        self.assertEqual(self.owner.issue(self.ticket).generation,2)

    def test_reentrant_finish_and_retire_cannot_reuse_finalizing_slot(self):
        def analyze(*args):
            self.assertEqual(self.owner.state(self.handle),'FINALIZING')
            with self.assertRaises(ValueError):
                self.owner.retire(self.handle)
            result = completion.finish_generation(self.owner,self.handle,self.record,10.62)
            self.assertEqual(result.status,'REQUEST_REJECTED')
            return CompletedHealth(None,'CAPTURE_REJECTED')
        with patch.object(completion,'finalize',side_effect=analyze):
            completion.finish_generation(self.owner,self.handle,self.record,10.62)
        self.assertEqual(self.owner.state(self.handle),'DONE')

    def test_deadline_failure_consumed_before_reclamation(self):
        result = completion.finish_generation(self.owner,self.handle,self.record,10.76)
        self.assertEqual(result.status,'DEADLINE_REJECTED')
        self.assertEqual(self.owner.state(self.handle),'DONE')
        self.owner.retire(self.handle)
        self.assertEqual(completion.finish_generation(self.owner,self.handle,self.record,10.62).status,'REQUEST_REJECTED')


class CapstoneTests(unittest.TestCase):
    def test_three_generations_and_no_wrap(self):
        demo = capstone.run()
        self.assertEqual(demo.generations,(1,2,3))
        self.assertTrue(demo.exhausted)

    def test_only_three_normal_completions_reach_analysis(self):
        with patch.object(completion,'finalize',wraps=completion.finalize) as infer:
            demo = capstone.run()
        self.assertEqual(infer.call_count,3)
        self.assertEqual([r.status for r in demo.results],
                         ['PASS','REQUEST_REJECTED','REQUEST_REJECTED','FAIL',
                          'REQUEST_REJECTED','REQUEST_REJECTED','UNCERTAIN','REQUEST_REJECTED'])

    def test_stale_results_have_no_bounds(self):
        self.assertTrue(all(r.bounds is None for r in capstone.run().results if r.status=='REQUEST_REJECTED'))


if __name__ == '__main__':
    unittest.main()
