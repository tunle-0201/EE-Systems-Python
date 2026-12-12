"""CL: exact ramp propagation, persistent filter lag and calibrated bounds."""

import dataclasses
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                      "08_Robotics_Autonomous_Driving_and_Control"))
from afe_edge_exact_ramp_filter import RampFilter,generate_filtered
from afe_edge_settled_ramp_compensation import settled_data,fit_filtered
from afe_edge_calibrated_health_bounds import filtered_bounds
from afe_edge_filtered_health_capstone import run
from pulse_edge_capacitor_measurement import PulseData


class FilterTests(unittest.TestCase):
    def test_step_response_matches_analytic_exponential(self):
        frontend=RampFilter(tau=0.003,voltage=3.3)
        measured=frontend.advance(3.0,0,0.006)
        self.assertAlmostEqual(measured,3.0+0.3*math.exp(-2),places=14)

    def test_ramp_response_matches_closed_form_solution(self):
        frontend=RampFilter(tau=0.003,voltage=3.3)
        u0,slope,time=3.25,-2.5,0.020
        expected=u0+slope*(time-0.003)+(3.3-u0+slope*0.003)*math.exp(-time/0.003)
        self.assertAlmostEqual(frontend.advance(u0,slope,time),expected,places=13)

    def test_subdividing_same_ramp_preserves_endpoint(self):
        whole,split=RampFilter(),RampFilter()
        expected=whole.advance(3.25,-2.5,0.040)
        for k in range(40):
            split.advance(3.25-2.5*k*0.001,-2.5,0.001)
        self.assertAlmostEqual(split.voltage,expected,places=13)

    def test_invalid_ramp_does_not_mutate_state(self):
        frontend=RampFilter()
        for args in ((3.0,0,0),(math.nan,0,0.001),(3.0,-1e8,0.001)):
            with self.assertRaises(ValueError):
                frontend.advance(*args)
            self.assertEqual(frontend.voltage,3.3)
        with self.assertRaises(ValueError):
            RampFilter(tau=0)


class CompensationTests(unittest.TestCase):
    def test_window_starts_after_eight_tau_upper_and_keeps_enough_samples(self):
        data=generate_filtered()
        selected=settled_data(data)
        self.assertEqual(len(selected.samples),75)
        self.assertAlmostEqual(selected.samples[0][0],0.026)
        self.assertGreaterEqual(selected.samples[0][0],8*0.0032)
        self.assertEqual(data.samples[-1],selected.samples[-1])
        self.assertEqual(len(data.samples),100)

    def test_exact_asymptotic_ramp_needs_intercept_correction(self):
        # Independent physical fixture: true intercept3.25, slope-2.5, lag +7.5mV.
        data=PulseData(0.1,3.3,tuple((k*0.001,3.2575-2.5*k*0.001)
                                    for k in range(1,101)),0)
        result=fit_filtered(data,tau_est=0.003,tau_low=0.003,tau_high=0.003)
        self.assertAlmostEqual(result.raw.capacitance,0.040,places=12)
        self.assertAlmostEqual(result.raw.esr,0.425,places=12)
        self.assertAlmostEqual(result.corrected_esr,0.5,places=12)
        self.assertLess(result.raw.residual_rms,1e-12)

    def test_small_residual_and_waiting_do_not_remove_ramp_lag_bias(self):
        result=fit_filtered(generate_filtered())
        self.assertLess(result.raw.residual_rms,1e-4)
        self.assertLess(result.raw.esr,0.45)
        self.assertAlmostEqual(result.corrected_esr,0.5,delta=0.01)

    def test_bad_calibration_and_insufficient_settled_data_rejected(self):
        data=generate_filtered()
        with self.assertRaises(ValueError):
            fit_filtered(data,tau_est=0.004)
        with self.assertRaises(ValueError):
            settled_data(data,tau_high=0.020)
        with self.assertRaises(ValueError):
            settled_data(data,tau_high=0)


class BoundsTests(unittest.TestCase):
    def test_true_parameters_covered_across_declared_tau_current_noise_limits(self):
        for capacitance in (0.028,0.040):
            for esr in (0.5,1.04):
                for tau in (0.0028,0.0032):
                    for current in (0.099,0.101):
                        for seed in range(3):
                            data=generate_filtered(capacitance,esr,tau=tau,actual_current=current,seed=seed)
                            interval=filtered_bounds(data)
                            self.assertLessEqual(interval.c_low,capacitance+1e-12)
                            self.assertGreaterEqual(interval.c_high,capacitance-1e-12)
                            self.assertLessEqual(interval.r_low,esr+1e-12)
                            self.assertGreaterEqual(interval.r_high,esr-1e-12)

    def test_wider_voltage_error_widens_intervals_on_same_window(self):
        data=generate_filtered()
        narrow=filtered_bounds(data)
        wide=filtered_bounds(dataclasses.replace(data,voltage_error_bound=data.voltage_error_bound*2))
        self.assertLess(wide.c_low,narrow.c_low)
        self.assertGreater(wide.c_high,narrow.c_high)
        self.assertLess(wide.r_low,narrow.r_low)
        self.assertGreater(wide.r_high,narrow.r_high)

    def test_lower_tau_bound_reduces_esr_lower_bound(self):
        data=generate_filtered()
        narrow=filtered_bounds(data)
        wide=filtered_bounds(data,tau_low=0.0025)
        self.assertLess(wide.r_low,narrow.r_low)
        self.assertEqual(wide.r_high,narrow.r_high)

    def test_unresolved_slope_and_invalid_priors_rejected(self):
        data=generate_filtered()
        with self.assertRaises(ValueError):
            filtered_bounds(dataclasses.replace(data,voltage_error_bound=0.2))
        for kwargs in ({"current_fraction":1},{"c_min_prior":0},{"r_max_prior":-1},
                       {"tau_low":0.004,"tau_high":0.0032}):
            with self.assertRaises(ValueError):
                filtered_bounds(data,**kwargs)


class IntegrationTests(unittest.TestCase):
    def test_four_model_aware_health_decisions(self):
        results=run()
        self.assertEqual([result.status for result in results],["PASS","FAIL","UNCERTAIN","FAIL"])
        self.assertTrue(all(result.retained_samples==75 for result in results))

    def test_hidden_esr_failure_is_not_accepted_from_raw_fit(self):
        hidden=run()[1]
        self.assertTrue(hidden.raw_point_pass)
        self.assertLess(hidden.raw_esr,1)
        self.assertGreater(hidden.corrected_esr,1)
        self.assertGreater(hidden.interval.r_low,1)
        self.assertEqual(hidden.status,"FAIL")

    def test_near_limit_remains_uncertain_with_declared_error_bounds(self):
        boundary=run()[2]
        self.assertTrue(boundary.raw_point_pass)
        self.assertLess(boundary.interval.r_low,1)
        self.assertGreater(boundary.interval.r_high,1)
        self.assertEqual(boundary.status,"UNCERTAIN")

    def test_scenario_intervals_contain_synthetic_truth(self):
        for result,capacitance,esr in zip(run(),(0.04,0.04,0.04,0.028),(0.5,1.04,1.0,0.8)):
            self.assertLessEqual(result.interval.c_low,capacitance)
            self.assertGreaterEqual(result.interval.c_high,capacitance)
            self.assertLessEqual(result.interval.r_low,esr)
            self.assertGreaterEqual(result.interval.r_high,esr)


if __name__=="__main__":
    unittest.main()
