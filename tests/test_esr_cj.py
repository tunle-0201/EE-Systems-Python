"""CJ: circuit identities, analytic discharge limit and conservative screening."""

import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                      "08_Robotics_Autonomous_Driving_and_Control"))
from esr_edge_constant_power_operating_point import operating_point,LoadCollapse
from esr_edge_discharge_energy_observer import ESRDischarge
from esr_edge_conservative_commit_budget import screen
from esr_edge_hold_up_corner_capstone import simulate,run
from hold_edge_flash_energy_budget import plan


class OperatingPointTests(unittest.TestCase):
    def test_terminal_power_and_series_voltage_drop_identities(self):
        for esr in (0,0.1,0.5,1):
            point=operating_point(3.3,esr,0.5/0.9)
            self.assertAlmostEqual(point.terminal*point.current,0.5/0.9,places=14)
            self.assertAlmostEqual(3.3-point.terminal,esr*point.current,places=14)
            self.assertAlmostEqual(point.loss,esr*point.current**2,places=14)

    def test_zero_and_tiny_esr_avoid_cancellation(self):
        ideal=operating_point(3.3,0,0.5)
        tiny=operating_point(3.3,1e-12,0.5)
        self.assertEqual(ideal.terminal,3.3)
        self.assertAlmostEqual(ideal.current,0.5/3.3,places=14)
        self.assertAlmostEqual(tiny.current,ideal.current,places=12)

    def test_static_fold_at_and_above_maximum_power_rejected(self):
        for power in (1.0,1.01):
            with self.assertRaises(LoadCollapse):
                operating_point(2,1,power)
        point=operating_point(2,1,1-1e-6)
        self.assertLess(point.current,1)
        self.assertGreater(point.terminal,1)

    def test_zero_load_has_no_drop_or_loss(self):
        point=operating_point(0,100,0)
        self.assertEqual((point.current,point.terminal,point.loss),(0,0,0))

    def test_bad_circuit_parameters_rejected(self):
        for args in ((-1,1,0.5),(3.3,-1,0.5),(3.3,1,-1),(math.nan,1,1)):
            with self.assertRaises(ValueError):
                operating_point(*args)


class DischargeTests(unittest.TestCase):
    def test_zero_esr_matches_analytic_constant_power_solution(self):
        cap=ESRDischarge(0.02,3.3,0)
        for _ in range(300):
            cap.step(0.5/0.9,0.0001)
        exact=math.sqrt(3.3**2-2*(0.5/0.9)*0.03/0.02)
        self.assertAlmostEqual(cap.voltage,exact,places=11)
        self.assertEqual(cap.esr_energy,0)

    def test_energy_balance_includes_positive_esr_heat(self):
        cap=ESRDischarge(0.02,3.3,1)
        for _ in range(300):
            cap.step(0.5/0.9,0.0001)
        self.assertGreater(cap.esr_energy,0)
        self.assertAlmostEqual(cap.load_energy,(0.5/0.9)*0.03,places=13)
        self.assertLess(abs(cap.energy_residual),1e-11)
        self.assertGreater(cap.initial_energy-0.5*cap.capacitance*cap.voltage**2,cap.load_energy)

    def test_timestep_refinement_preserves_endpoint_and_energy(self):
        values=[]
        for dt in (0.001,0.0005,0.00025):
            cap=ESRDischarge(0.02,3.3,1)
            for _ in range(round(0.03/dt)):
                cap.step(0.5/0.9,dt)
            values.append(cap.voltage)
            self.assertLess(abs(cap.energy_residual),1e-8)
        self.assertLess(abs(values[1]-values[2]),abs(values[0]-values[2]))
        self.assertAlmostEqual(values[0],values[2],places=7)

    def test_stage_failure_and_invalid_interval_are_atomic(self):
        cap=ESRDischarge(1e-9,3.3,1)
        before=vars(cap).copy()
        with self.assertRaises(LoadCollapse):
            cap.step(0.5,0.001)
        self.assertEqual(vars(cap),before)
        for dt in (0,-1,0.002,math.nan):
            with self.assertRaises(ValueError):
                cap.step(0.5,dt)
            self.assertEqual(vars(cap),before)


class ConservativeBudgetTests(unittest.TestCase):
    def test_no_esr_limit_matches_ideal_energy_budget(self):
        duration=0.0358
        ideal=plan(308,0.02,3.2,True,efficiency=0.85)
        result=screen(0.02*0.8,3.2,0,duration)
        self.assertAlmostEqual(result.available_j,ideal.available_j)
        self.assertAlmostEqual(result.required_j,ideal.required_j)
        self.assertAlmostEqual(result.capacitor_cutoff,2.7)

    def test_esr_cutoff_accounts_for_terminal_floor_and_loss_bound(self):
        result=screen(0.032,3.2,1,0.0358)
        cutoff=2.7+(0.5/0.85)/2.7
        self.assertAlmostEqual(result.capacitor_cutoff,cutoff)
        at_cutoff=operating_point(cutoff,1,0.5/0.85)
        self.assertAlmostEqual(at_cutoff.terminal,2.7,places=12)
        self.assertAlmostEqual(result.required_j,1.1*0.0358*((0.5/0.85)+((0.5/0.85)/2.7)**2))

    def test_more_esr_reduces_available_and_increases_required_energy(self):
        low=screen(0.032,3.2,0.1,0.0358)
        high=screen(0.032,3.2,1,0.0358)
        self.assertLess(high.available_j,low.available_j)
        self.assertGreater(high.required_j,low.required_j)
        self.assertGreater(high.capacitor_cutoff,low.capacitor_cutoff)

    def test_qualification_initial_voltage_and_fold_policy_reject(self):
        self.assertFalse(screen(0.1,3.3,1,0.0358,qualified=False).allowed)
        self.assertFalse(screen(0.1,2.8,1,0.0358).allowed)
        self.assertFalse(screen(0.1,3.3,20,0.0358).allowed)

    def test_invalid_budget_parameters(self):
        for kwargs in ({"efficiency":0},{"floor":0},{"margin":0.5},{"qualified":1}):
            with self.assertRaises(ValueError):
                screen(0.032,3.2,1,0.0358,**kwargs)


class CornerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.small,cls.large=run()

    def test_ideal_acceptance_does_not_hide_esr_corner_failures(self):
        self.assertTrue(self.small.ideal_allowed)
        self.assertFalse(self.small.esr_allowed)
        self.assertEqual((self.small.survivors,self.small.cases),(38,48))

    def test_conservative_accepted_example_survives_all_declared_corners(self):
        self.assertTrue(self.large.esr_allowed)
        self.assertEqual((self.large.survivors,self.large.cases),(48,48))
        self.assertGreater(self.large.min_terminal,2.7)
        self.assertLess(self.large.max_energy_residual,1e-10)
        self.assertLess(self.small.max_energy_residual,1e-10)

    def test_terminal_can_fail_immediately_despite_positive_stored_energy(self):
        result=simulate(0.04,3.1,2,0.5,0.9,0.0358)
        self.assertFalse(result.survived)
        self.assertEqual(result.elapsed_s,0)
        self.assertLess(result.min_terminal,2.7)

    def test_collapse_and_invalid_simulation_bounds(self):
        self.assertFalse(simulate(0.02,1.0,1.0,1.0,0.9,0.01).survived)
        for kwargs in ({"dt":1e-9},{"duration":0},{"efficiency":0}):
            args=dict(capacitance=0.02,voltage=3.3,esr=1,power=0.5,efficiency=0.9,duration=0.0358)
            args.update(kwargs)
            with self.assertRaises(ValueError):
                simulate(**args)


if __name__=="__main__":
    unittest.main()
