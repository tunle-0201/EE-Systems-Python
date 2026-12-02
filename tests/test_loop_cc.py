"""CC checks equations against sine experiments and known polynomial roots."""

import cmath
import math
from pathlib import Path
import random
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                      "08_Robotics_Autonomous_Driving_and_Control"))
from ident_edge_arx_least_squares import ARXModel
from loop_edge_discrete_frequency_response import actuator_response
from loop_edge_backward_euler_pi import SampledPI,pi_response
from loop_edge_schur_stability import characteristic,schur
from loop_edge_pi_screening_capstone import model_grid,simulate,screen,run


def plant(gain=0.85,tau=0.020,delay=7):
    a=math.exp(-0.001/tau)
    return ARXModel(a,gain*(1-a),0,delay,0.001)


def polynomial_from_roots(roots):
    coefficients=[1.0]
    for root in roots:
        result=[0j]*(len(coefficients)+1)
        for i,value in enumerate(coefficients):
            result[i]+=value
            result[i+1]-=value*root
        coefficients=result
    assert all(abs(v.imag)<1e-10 for v in coefficients)
    return [v.real for v in coefficients]


class FrequencyTests(unittest.TestCase):
    def test_dc_matches_equilibrium_gain(self):
        self.assertAlmostEqual(actuator_response(plant(),0).real,0.85)
        self.assertEqual(actuator_response(plant(),0).imag,0)

    def test_delay_only_changes_phase(self):
        base=actuator_response(plant(delay=0),10)
        delayed=actuator_response(plant(delay=7),10)
        self.assertAlmostEqual(abs(base),abs(delayed))
        self.assertAlmostEqual(cmath.phase(delayed/base),-math.tau*10*0.007)

    def test_frequency_matches_measured_sine_response_with_correct_indexing(self):
        model=plant()
        commands=[0.001*math.cos(math.tau*10*k*model.dt) for k in range(4000)]
        y=[0.0]
        for k in range(4000):
            u=commands[k-model.delay] if k>=model.delay else 0.0
            y.append(model.a*y[-1]+model.b*u)
        numerator=sum(y[k]*cmath.exp(-1j*math.tau*10*k*model.dt) for k in range(3000,4000))
        denominator=sum(commands[k]*cmath.exp(-1j*math.tau*10*k*model.dt) for k in range(3000,4000))
        self.assertLess(abs(numerator/denominator-actuator_response(model,10)),1e-11)

    def test_frequency_bounds_and_offset_invariance(self):
        model=plant()
        shifted=ARXModel(model.a,model.b,0.001,7,0.001)
        self.assertEqual(actuator_response(model,100),actuator_response(shifted,100))
        self.assertTrue(math.isfinite(abs(actuator_response(model,500))))
        for hz in (-1,501,math.nan,math.inf):
            with self.assertRaises(ValueError):
                actuator_response(model,hz)


class PITests(unittest.TestCase):
    def test_backward_euler_integrates_current_error_before_output(self):
        controller=SampledPI(0.5,30,limit=None)
        for expected in (0.00053,0.00056,0.00059):
            self.assertAlmostEqual(controller.step(0.001),expected)

    def test_linear_frequency_response_matches_demodulated_pi(self):
        controller=SampledPI(0.5,30,limit=None)
        inputs=[0.001*math.cos(math.tau*10*k*0.001) for k in range(4000)]
        outputs=[controller.step(value) for value in inputs]
        numerator=sum(outputs[k]*cmath.exp(-1j*math.tau*10*k*0.001) for k in range(3000,4000))
        denominator=sum(inputs[k]*cmath.exp(-1j*math.tau*10*k*0.001) for k in range(3000,4000))
        self.assertLess(abs(numerator/denominator-pi_response(0.5,30,0.001,10)),1e-11)

    def test_saturation_both_signs_prevents_windup(self):
        for sign in (-1,1):
            controller=SampledPI(2,100)
            for _ in range(100):
                self.assertEqual(controller.step(sign*0.1),sign*0.01)
            self.assertEqual(controller.integral,0)
            self.assertEqual(controller.step(0),0)

    def test_integral_can_unwind_from_saturation(self):
        controller=SampledPI(0,100)
        for _ in range(100):
            controller.step(0.02)
        self.assertAlmostEqual(controller.integral,0.01)
        self.assertAlmostEqual(controller.step(-0.02),0.008)

    def test_invalid_inputs_preserve_integral(self):
        controller=SampledPI(2,30)
        controller.step(0.001)
        before=controller.integral
        for error in (math.nan,math.inf,1e308):
            with self.assertRaises(ValueError):
                controller.step(error)
            self.assertEqual(controller.integral,before)
        for args in ((-1,30,0.001),(1,0,0.001),(1,30,0.02)):
            with self.assertRaises(ValueError):
                SampledPI(*args)
        with self.assertRaises(ValueError):
            SampledPI(1,30,limit=0)
        with self.assertRaises(ValueError):
            pi_response(1,30,0.001,0)


class SchurTests(unittest.TestCase):
    def test_known_real_roots_and_coefficient_scale_invariance(self):
        for roots,status in (((0,0.2,-0.7),"stable"),((0.2,1.1),"unstable"),
                             ((-1.2,0.3),"unstable"),((1.0,),"boundary"),((-1.0,),"boundary")):
            coefficients=polynomial_from_roots(roots)
            for scale in (1,1e-6,-100):
                self.assertEqual(schur([v*scale for v in coefficients]).status,status)

    def test_conjugate_pairs_inside_and_outside_unit_circle(self):
        for radius,status in ((0.8,"stable"),(1.05,"unstable")):
            pole=cmath.rect(radius,0.7)
            self.assertEqual(schur(polynomial_from_roots((pole,pole.conjugate(),0.2))).status,status)

    def test_many_independent_known_root_fixtures(self):
        rng=random.Random(280)
        for _ in range(30):
            roots=[rng.uniform(-0.6,0.6) for _ in range(6)]
            self.assertEqual(schur(polynomial_from_roots(roots)).status,"stable")
            roots.append(1.15)
            self.assertEqual(schur(polynomial_from_roots(roots)).status,"unstable")

    def test_near_boundary_is_not_accepted(self):
        self.assertEqual(schur((1,-(1-1e-12))).status,"boundary")
        for coefficients in ((0,1),(1,math.nan),(1,),[1]+[0]*35):
            with self.assertRaises(ValueError):
                schur(coefficients)

    def test_zero_delay_characteristic_matches_quadratic_roots(self):
        model=plant(delay=0)
        coefficients=characteristic(model,0.5,30)
        _,b,c=coefficients
        roots=((-b+cmath.sqrt(b*b-4*c))/2,(-b-cmath.sqrt(b*b-4*c))/2)
        self.assertEqual(schur(coefficients).status,"stable" if max(map(abs,roots))<1 else "unstable")
        self.assertAlmostEqual(sum(roots).real,1+model.a-model.b*(0.5+0.030))

    def test_characteristic_annihilates_autonomous_loop_sequence(self):
        for delay in (0,3,12):
            model=plant(delay=delay)
            coefficients=characteristic(model,0.5,30)
            controller=SampledPI(0.5,30,limit=None)
            y=[0.001]
            commands=[]
            for k in range(100):
                commands.append(controller.step(-y[k]))
                delayed=commands[k-delay] if k>=delay else 0
                y.append(model.a*y[k]+model.b*delayed)
            for t in range(len(coefficients),len(y)):
                residual=sum(value*y[t-j] for j,value in enumerate(coefficients))
                self.assertAlmostEqual(residual,0,places=15)


class ScreeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.selected,cls.results,cls.cases=run()

    def test_identified_grid_ranking_and_unstable_candidate_rejection(self):
        self.assertEqual(len(self.cases),54)
        self.assertEqual((self.selected.kp,self.selected.ki),(1,50))
        self.assertEqual(self.selected.stable_cases,54)
        self.assertLess(self.selected.worst_iae,8e-7)
        self.assertLess(self.selected.worst_peak_ratio,1.2)
        self.assertLess(self.results[-1].stable_cases,54)
        self.assertIsNone(self.results[-1].worst_iae)
        for model in self.cases:
            self.assertEqual(model.c,0)
            result=simulate(model,self.selected.kp,self.selected.ki)
            self.assertFalse(result.saturated)
            self.assertAlmostEqual(result.final_ratio,1,delta=1e-5)

    def test_saturation_is_reported_and_linear_screen_not_reused_as_proof(self):
        result=simulate(plant(),1,50,reference=0.02)
        self.assertTrue(result.saturated)
        self.assertLess(result.final_ratio,0.5)

    def test_model_grid_parameters_and_empty_inputs(self):
        cases=model_grid((plant(),))
        self.assertEqual(len(cases),27)
        self.assertAlmostEqual(min(model.gain for model in cases),0.765)
        self.assertAlmostEqual(max(model.tau for model in cases),0.024)
        self.assertEqual(set(model.delay for model in cases),{7,10,12})
        with self.assertRaises(ValueError):
            model_grid(())
        with self.assertRaises(ValueError):
            screen(())
        with self.assertRaises(ValueError):
            screen((plant(),),((100,1000),))

    def test_invalid_simulation_parameters(self):
        for kwargs in ({"reference":0},{"samples":0},{"samples":10001}):
            with self.assertRaises(ValueError):
                simulate(plant(),1,50,**kwargs)
        model=plant()
        with self.assertRaises(ValueError):
            simulate(ARXModel(model.a,model.b,1e-6,7,0.001),1,50)


if __name__=="__main__":
    unittest.main()
