"""CK: pulse physics, independent line fixtures and bounded-instrument coverage."""

import dataclasses
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                      "08_Robotics_Autonomous_Driving_and_Control"))
from pulse_edge_capacitor_measurement import PulsePlant,PulseData,ADC_LSB,adc_voltage,generate
from pulse_edge_capacitance_esr_fit import fit
from pulse_edge_bounded_health_gate import HealthBounds,bounds,classify
from pulse_edge_capacitor_health_capstone import run


def exact_data(current=0.1,offset=0):
    # Independent fixture: slope -2.5 V/s =>40mF; step50mV =>0.5ohm.
    return PulseData(current,3.3+offset,
                     tuple((k*0.001,3.25-2.5*k*0.001+offset) for k in range(1,41)),0)


class MeasurementTests(unittest.TestCase):
    def test_terminal_step_and_exact_constant_current_droop(self):
        plant=PulsePlant()
        self.assertEqual(plant.terminal(0),3.3)
        self.assertAlmostEqual(plant.terminal(0.1),3.25)
        before=plant.voltage
        plant.terminal(0.1)
        self.assertEqual(plant.voltage,before)
        self.assertAlmostEqual(plant.advance(0.1,0.04),3.15)
        self.assertAlmostEqual(plant.terminal(0),3.2)

    def test_invalid_pulse_preserves_state(self):
        plant=PulsePlant()
        for current,dt in ((-1,0.01),(0.1,0),(math.nan,0.01)):
            with self.assertRaises(ValueError):
                plant.advance(current,dt)
            self.assertEqual(plant.voltage,3.3)
        tiny=PulsePlant(capacitance=0.001)
        with self.assertRaises(ValueError):
            tiny.advance(1,0.1)
        self.assertEqual(tiny.voltage,3.3)

    def test_adc_quantization_bound_and_rail_rejection(self):
        self.assertEqual(ADC_LSB,0.0000625)
        for k in range(100):
            voltage=2.8+k*0.00431
            self.assertLessEqual(abs(adc_voltage(voltage)-voltage),ADC_LSB/2+1e-14)
        for voltage in (0,4.096,-1,math.nan):
            with self.assertRaises(ValueError):
                adc_voltage(voltage)

    def test_experiment_is_reproducible_and_declares_total_voltage_bound(self):
        first=generate()
        self.assertEqual(first,generate())
        self.assertEqual(len(first.samples),40)
        self.assertAlmostEqual(first.voltage_error_bound,0.0001+ADC_LSB/2)
        self.assertNotEqual(first,generate(seed=12))


class FitTests(unittest.TestCase):
    def test_exact_independent_line_recovers_c_and_esr(self):
        result=fit(exact_data())
        self.assertAlmostEqual(result.capacitance,0.04,places=12)
        self.assertAlmostEqual(result.esr,0.5,places=12)
        self.assertAlmostEqual(result.slope,-2.5,places=12)
        self.assertLess(result.residual_rms,1e-12)

    def test_extrapolation_removes_first_sample_capacitor_droop(self):
        data=exact_data()
        naive=(data.pre_voltage-data.samples[0][1])/data.nominal_current
        self.assertAlmostEqual(naive,0.525)
        self.assertAlmostEqual(fit(data).esr,0.5,places=12)

    def test_wrong_nominal_current_biases_estimates_despite_small_residual(self):
        result=fit(exact_data(current=0.102))
        self.assertAlmostEqual(result.capacitance,0.0408,places=12)
        self.assertAlmostEqual(result.esr,0.05/0.102,places=12)
        self.assertLess(result.residual_rms,1e-12)

    def test_common_voltage_offset_cancels_from_c_and_esr(self):
        baseline=fit(exact_data())
        shifted=fit(exact_data(offset=0.01))
        self.assertAlmostEqual(baseline.capacitance,shifted.capacitance,places=12)
        self.assertAlmostEqual(baseline.esr,shifted.esr,places=12)

    def test_bad_times_short_or_flat_data_rejected(self):
        data=exact_data()
        for samples in (data.samples[:4],tuple(reversed(data.samples)),
                        tuple((k*0.001,3.2) for k in range(10)),
                        ((0.001,math.nan),)+data.samples[1:]):
            with self.assertRaises(ValueError):
                fit(dataclasses.replace(data,samples=samples))


class BoundsTests(unittest.TestCase):
    def test_zero_error_exact_line_reduces_to_point_values(self):
        interval=bounds(exact_data(),current_fraction=0)
        self.assertAlmostEqual(interval.c_low,0.04,places=12)
        self.assertAlmostEqual(interval.c_high,0.04,places=12)
        self.assertAlmostEqual(interval.r_low,0.5,places=12)
        self.assertAlmostEqual(interval.r_high,0.5,places=12)

    def test_declared_bounded_errors_cover_true_parameters_for_many_fixtures(self):
        for capacitance in (0.028,0.04):
            for esr in (0.1,0.5,1.4):
                for current in (0.099,0.101):
                    for seed in range(6):
                        interval=bounds(generate(capacitance,esr,actual_current=current,seed=seed))
                        self.assertLessEqual(interval.c_low,capacitance+1e-12)
                        self.assertGreaterEqual(interval.c_high,capacitance-1e-12)
                        self.assertLessEqual(interval.r_low,esr+1e-12)
                        self.assertGreaterEqual(interval.r_high,esr-1e-12)

    def test_wider_instrument_bounds_never_narrow_estimate_intervals(self):
        data=generate()
        narrow=bounds(data,current_fraction=0.005)
        wide=bounds(dataclasses.replace(data,voltage_error_bound=data.voltage_error_bound*2),0.02)
        self.assertLess(wide.c_low,narrow.c_low)
        self.assertGreater(wide.c_high,narrow.c_high)
        self.assertLess(wide.r_low,narrow.r_low)
        self.assertGreater(wide.r_high,narrow.r_high)

    def test_health_classification_distinguishes_failure_from_ambiguity(self):
        self.assertEqual(classify(HealthBounds(0.035,0.041,0.4,0.6)),"PASS")
        self.assertEqual(classify(HealthBounds(0.025,0.030,0.4,0.6)),"FAIL")
        self.assertEqual(classify(HealthBounds(0.035,0.041,1.1,1.4)),"FAIL")
        self.assertEqual(classify(HealthBounds(0.031,0.033,0.9,1.1)),"UNCERTAIN")

    def test_unresolved_span_and_invalid_error_bounds_rejected(self):
        data=exact_data()
        with self.assertRaises(ValueError):
            bounds(dataclasses.replace(data,voltage_error_bound=0.1))
        with self.assertRaises(ValueError):
            bounds(data,current_fraction=1)
        with self.assertRaises(ValueError):
            classify(HealthBounds(0.04,0.03,0.4,0.5))


class IntegrationTests(unittest.TestCase):
    def test_four_synthetic_health_and_commit_decisions(self):
        results=run()
        self.assertEqual([r.status for r in results],["PASS","FAIL","FAIL","UNCERTAIN"])
        self.assertEqual([r.commit_allowed for r in results],[True,False,False,False])
        self.assertAlmostEqual(results[0].estimated_c,0.04,delta=0.001)
        self.assertAlmostEqual(results[0].estimated_r,0.5,delta=0.02)

    def test_boundary_point_estimate_cannot_override_interval_gate(self):
        boundary=run()[-1]
        self.assertGreater(boundary.estimated_c,0.032)
        self.assertLess(boundary.estimated_r,1.0)
        self.assertLess(boundary.interval.c_low,0.032)
        self.assertGreater(boundary.interval.r_high,1.0)
        self.assertFalse(boundary.commit_allowed)

    def test_capstone_bounds_contain_each_synthetic_truth(self):
        for result,capacitance,esr in zip(run(),(0.04,0.028,0.04,0.032),(0.5,1.3,1.4,1.0)):
            self.assertLessEqual(result.interval.c_low,capacitance)
            self.assertGreaterEqual(result.interval.c_high,capacitance)
            self.assertLessEqual(result.interval.r_low,esr)
            self.assertGreaterEqual(result.interval.r_high,esr)


if __name__=="__main__":
    unittest.main()
