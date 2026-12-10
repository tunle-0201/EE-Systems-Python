"""CI: energy identities, supervisor timing and last-gasp recovery model."""

import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                      "08_Robotics_Autonomous_Driving_and_Control"))
from hold_edge_capacitor_energy import HoldUpCapacitor
from hold_edge_power_good_qualifier import PowerGood
from hold_edge_flash_energy_budget import FlashTiming,plan
from hold_edge_last_gasp_commit_capstone import TimedFlash,run
from persist_edge_nor_flash_model import NorFlash
from persist_edge_two_slot_journal import MAX_PAYLOAD
from runtime_edge_wrapping_microsecond_timer import add_us


class CapacitorTests(unittest.TestCase):
    def test_stored_usable_energy_and_analytic_floor_time(self):
        cap=HoldUpCapacitor(0.010)
        self.assertAlmostEqual(cap.energy,0.05445)
        self.assertAlmostEqual(cap.energy_to(2.7),0.018)
        time=cap.energy_to(2.7)*0.9/0.5
        self.assertAlmostEqual(time,0.0324)
        self.assertAlmostEqual(cap.consume(0.5,time),2.7,places=12)

    def test_energy_removed_equals_output_work_divided_by_efficiency(self):
        cap=HoldUpCapacitor(0.020)
        before=cap.energy
        cap.consume(0.5,0.010,0.9)
        self.assertAlmostEqual(before-cap.energy,0.5*0.010/0.9,places=14)

    def test_constant_power_substeps_match_single_interval(self):
        whole,split=HoldUpCapacitor(0.020),HoldUpCapacitor(0.020)
        whole.consume(0.5,0.030)
        for _ in range(300):
            split.consume(0.5,0.0001)
        self.assertAlmostEqual(whole.voltage,split.voltage,places=11)

    def test_numerical_zero_clamp_and_floor_above_voltage(self):
        cap=HoldUpCapacitor(0.001)
        self.assertEqual(cap.consume(1,1),0)
        self.assertEqual(cap.energy_to(2.7),0)

    def test_invalid_capacitor_or_load_does_not_mutate_voltage(self):
        for capacitance in (0,math.inf,11):
            with self.assertRaises(ValueError):
                HoldUpCapacitor(capacitance)
        cap=HoldUpCapacitor(0.01)
        for args in ((-1,0.01,0.9),(1,0,0.9),(1,0.01,0),(math.nan,0.01,0.9)):
            with self.assertRaises(ValueError):
                cap.consume(*args)
            self.assertEqual(cap.voltage,3.3)


class SupervisorTests(unittest.TestCase):
    def test_qualification_at_exact_elapsed_threshold(self):
        monitor=PowerGood()
        self.assertFalse(monitor.sample(3.3,0))
        self.assertFalse(monitor.sample(3.3,199))
        self.assertTrue(monitor.sample(3.3,200))

    def test_interrupted_rise_restarts_qualification(self):
        monitor=PowerGood()
        monitor.sample(3.3,0)
        self.assertFalse(monitor.sample(3.14,100))
        self.assertFalse(monitor.sample(3.3,200))
        self.assertFalse(monitor.sample(3.3,399))
        self.assertTrue(monitor.sample(3.3,400))

    def test_hysteresis_holds_good_in_band_and_deasserts_immediately(self):
        monitor=PowerGood()
        monitor.sample(3.3,0)
        monitor.sample(3.3,200)
        self.assertTrue(monitor.sample(3.0,300))
        self.assertFalse(monitor.sample(2.7,301))
        self.assertFalse(monitor.sample(3.0,400))
        self.assertFalse(monitor.sample(3.3,500))
        self.assertTrue(monitor.sample(3.3,700))

    def test_uint32_wrap_during_qualification(self):
        monitor=PowerGood()
        start=0xfffffff0
        self.assertFalse(monitor.sample(3.3,start))
        self.assertTrue(monitor.sample(3.3,add_us(start,200)))

    def test_invalid_voltage_clock_or_threshold_is_rejected_atomically(self):
        monitor=PowerGood()
        monitor.sample(3.3,100)
        before=vars(monitor).copy()
        for voltage,now in ((math.nan,200),(3.3,99),(-1,200)):
            with self.assertRaises(ValueError):
                monitor.sample(voltage,now)
            self.assertEqual(vars(monitor),before)
        with self.assertRaises(ValueError):
            PowerGood(rising=2.7,falling=3.0)


class BudgetTests(unittest.TestCase):
    def test_transaction_page_rounding_includes_marker_and_reserve(self):
        # Body=header11+payload+CRC4, so payload1 fits exactly one page.
        one=plan(1,0.02,3.3,True)
        two=plan(2,0.02,3.3,True)
        self.assertEqual((one.pages,two.pages),(1,2))
        result=plan(308,0.02,3.3,True)
        self.assertEqual(result.pages,21)
        self.assertAlmostEqual(result.duration_s,0.0358)
        self.assertAlmostEqual(result.required_j,1.1*0.5*0.0358/0.9)

    def test_small_large_capacitance_and_qualification_gate(self):
        small=plan(308,0.01,3.3,True)
        large=plan(308,0.02,3.3,True)
        self.assertAlmostEqual(small.available_j,0.0144)
        self.assertAlmostEqual(large.available_j,0.0288)
        self.assertFalse(small.allowed)
        self.assertTrue(large.allowed)
        self.assertFalse(plan(308,0.02,3.3,False).allowed)

    def test_more_uncertainty_or_load_never_improves_budget(self):
        base=plan(308,0.02,3.3,True)
        uncertain=plan(308,0.02,3.3,True,tolerance=0.5)
        loaded=plan(308,0.02,3.3,True,power=1)
        self.assertLess(uncertain.available_j,base.available_j)
        self.assertGreater(loaded.required_j,base.required_j)
        self.assertFalse(uncertain.allowed)
        self.assertFalse(loaded.allowed)

    def test_invalid_budget_parameters(self):
        for kwargs in ({"tolerance":1},{"power":0},{"efficiency":0},{"margin":0.5}):
            with self.assertRaises(ValueError):
                plan(308,0.02,3.3,True,**kwargs)
        with self.assertRaises(ValueError):
            plan(MAX_PAYLOAD+1,0.02,3.3,True)
        with self.assertRaises(ValueError):
            FlashTiming(erase_s=0)


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.small,cls.skipped,cls.large=run()

    def test_three_scenarios_recover_correct_generation(self):
        self.assertEqual([v.outcome for v in (self.small,self.skipped,self.large)],
                         ["brownout","skipped","committed"])
        self.assertEqual([v.recovered_generation for v in (self.small,self.skipped,self.large)],[0,0,1])
        self.assertFalse(self.small.allowed)
        self.assertTrue(self.large.allowed)

    def test_rejected_commit_spends_no_flash_actions_or_capacitor_energy(self):
        self.assertEqual(self.skipped.byte_actions,0)
        self.assertEqual(self.skipped.operation_ms,0)
        self.assertEqual(self.skipped.final_voltage,3.3)

    def test_successful_commit_matches_analytic_energy_and_timing(self):
        actual_time=0.025+22*0.0004
        expected_voltage=math.sqrt(3.3**2-2*0.5*actual_time/(0.020*0.9))
        self.assertEqual(self.large.byte_actions,836)
        self.assertAlmostEqual(self.large.operation_ms,33.8,places=9)
        self.assertAlmostEqual(self.large.final_voltage,expected_voltage,places=10)
        self.assertGreater(self.large.final_voltage,2.7)

    def test_brownout_happens_near_analytic_hold_up_time(self):
        self.assertGreaterEqual(self.small.operation_ms,32.4)
        self.assertLess(self.small.operation_ms,32.5)
        self.assertLessEqual(self.small.final_voltage,2.7)
        self.assertLess(self.small.byte_actions,836)

    def test_invalid_flash_page_does_not_consume_hold_up_energy(self):
        cap=HoldUpCapacitor(0.02)
        monitor=PowerGood()
        monitor.sample(3.3,0)
        monitor.sample(3.3,200)
        flash=TimedFlash(NorFlash().image(),cap,monitor)
        with self.assertRaises(ValueError):
            flash.program(15,b"\x00\x00")
        self.assertEqual((flash.actions,flash.elapsed_s,cap.voltage),(0,0,3.3))


if __name__=="__main__":
    unittest.main()
