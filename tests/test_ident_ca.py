"""CA regression: python -m unittest discover -s tests -v."""

import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                      "08_Robotics_Autonomous_Driving_and_Control"))
from ident_edge_prbs_excitation import PRBS7
from ident_edge_arx_least_squares import ARXModel,fit_arx,solve3
from ident_edge_delay_model_selection import select_delay,free_run_rms
from ident_edge_actuator_identification_capstone import generate_experiment,run


class ExcitationTests(unittest.TestCase):
    def test_lfsr_has_127_unique_nonzero_states(self):
        signal=PRBS7(hold_samples=1)
        initial=signal.state
        states=[]
        values=[]
        for _ in range(127):
            states.append(signal.state)
            values.append(signal.next())
        self.assertEqual(len(set(states)),127)
        self.assertNotIn(0,states)
        self.assertEqual(signal.state,initial)
        self.assertEqual(sorted((values.count(0.006),values.count(-0.006))),[63,64])

    def test_sample_hold_bounds_period_and_reproducibility(self):
        a,b=PRBS7(),PRBS7()
        first=[a.next() for _ in range(1016)]
        second=[a.next() for _ in range(1016)]
        self.assertEqual(first,second)
        self.assertEqual(first,[b.next() for _ in range(1016)])
        self.assertEqual(set(first),{-0.006,0.006})
        for k in range(0,1016,8):
            self.assertEqual(len(set(first[k:k+8])),1)

    def test_invalid_waveform_parameters(self):
        for kwargs in ({"seed":0},{"seed":128},{"amplitude":0},{"amplitude":0.02},
                       {"hold_samples":0},{"hold_samples":1.5}):
            with self.assertRaises(ValueError):
                PRBS7(**kwargs)


class RegressionTests(unittest.TestCase):
    def test_three_by_three_solver_with_pivoting(self):
        solution=solve3([[0,2,1],[1,-2,-3],[2,3,1]],[3,0,7])
        for actual,expected in zip(solution,(1,2,-1)):
            self.assertAlmostEqual(actual,expected)

    def test_noise_free_fit_recovers_pole_gain_bias(self):
        data=generate_experiment(noise_std=0)
        model=fit_arx(data.commands,data.observations,1500,7)
        self.assertAlmostEqual(model.a,math.exp(-0.001/0.02),places=10)
        self.assertAlmostEqual(model.tau,0.02,places=10)
        self.assertAlmostEqual(model.gain,0.85,places=10)
        self.assertAlmostEqual(model.sensor_bias,0.0002,places=10)

    def test_constant_command_cannot_separate_gain_and_offset(self):
        commands=[0.004]*200
        outputs=[0.0]
        for _ in commands:
            outputs.append(0.9*outputs[-1]+0.0004)
        with self.assertRaises(ValueError):
            fit_arx(commands,outputs,200,0)

    def test_transport_delay_indexing(self):
        model=ARXModel(0.9,0.1,0,3,0.001)
        predictions=model.free_run([1]+[0]*7,0,0,8)
        self.assertEqual(predictions[:3],[0,0,0])
        self.assertAlmostEqual(predictions[3],0.1)  # y[d+1], not y[d].
        self.assertAlmostEqual(predictions[4],0.09)

    def test_free_run_uses_own_previous_prediction(self):
        model=ARXModel(0.5,0.2,0.01,0,0.001)
        for actual,expected in zip(model.free_run([0,0,0],1,0,3),(0.51,0.265,0.1425)):
            self.assertAlmostEqual(actual,expected)

    def test_invalid_model_bounds_and_data(self):
        for a,b in ((0,1),(1,1),(1.1,1),(0.9,-1)):
            with self.assertRaises(ValueError):
                ARXModel(a,b,0,0,0.001)
        with self.assertRaises(ValueError):
            fit_arx([0]*20,[0]*20,20,0)
        with self.assertRaises(ValueError):
            solve3([[1,0,0],[0,1,0],[0,0,math.nan]],[0,0,0])


class SelectionTests(unittest.TestCase):
    def test_validation_selects_true_integer_delay(self):
        data=generate_experiment()
        selected=select_delay(data.commands,data.observations,1500,2500)
        self.assertEqual(selected.model.delay,7)
        self.assertLess(selected.validation_rms,1e-5)
        scores=dict(selected.scores)
        self.assertLess(scores[7],scores[0]/5)

    def test_reserved_test_inputs_and_outputs_do_not_affect_selection(self):
        data=generate_experiment()
        original=select_delay(data.commands,data.observations,1500,2500)
        commands=list(data.commands)
        outputs=list(data.observations)
        commands[2500:]=[math.nan]*1500
        outputs[2501:]=[math.nan]*1500
        changed=select_delay(commands,outputs,1500,2500)
        self.assertEqual(original,changed)

    def test_validation_score_uses_withheld_outputs(self):
        data=generate_experiment(noise_std=0)
        model=fit_arx(data.commands,data.observations,1500,7)
        original=free_run_rms(model,data.commands,data.observations,1500,2500)
        modified=list(data.observations)
        for k in range(1501,2501):
            modified[k]+=0.001
        changed=free_run_rms(model,data.commands,modified,1500,2500)
        self.assertLess(original,1e-10)
        self.assertAlmostEqual(changed,0.001,places=10)

    def test_invalid_splits_candidates_and_scoring_ranges(self):
        commands=[0]*100
        outputs=[0]*101
        for split in ((5,50),(50,40),(50,101)):
            with self.assertRaises(ValueError):
                select_delay(commands,outputs,*split)
        for delays in ((),(-1,),(1.5,)):
            with self.assertRaises(ValueError):
                select_delay(commands,outputs,50,80,delays)
        with self.assertRaises(ValueError):
            free_run_rms(ARXModel(0.9,0.1,0,0,0.001),commands,outputs,101,102)


class IntegrationTests(unittest.TestCase):
    def test_noisy_offline_experiment_and_heldout_sine_test(self):
        result=run()
        self.assertEqual(result.delay,7)
        self.assertAlmostEqual(result.tau,0.020,delta=0.001)
        self.assertAlmostEqual(result.gain,0.85,delta=0.005)
        self.assertAlmostEqual(result.sensor_bias,0.0002,delta=2e-6)
        self.assertLess(result.test_rms,2e-5)
        self.assertLess(result.test_rms,result.zero_delay_test_rms/5)

    def test_other_unseen_plant_parameters(self):
        for gain,tau,delay,bias in ((0.6,0.035,3,-0.0001),(1.2,0.010,10,0.0004)):
            data=generate_experiment(gain=gain,tau=tau,delay=delay,bias=bias,noise_std=0)
            chosen=select_delay(data.commands,data.observations,1500,2500)
            self.assertEqual(chosen.model.delay,delay)
            self.assertAlmostEqual(chosen.model.tau,tau,places=9)
            self.assertAlmostEqual(chosen.model.gain,gain,places=9)
            self.assertLess(free_run_rms(chosen.model,data.commands,data.observations,2500,4000),1e-10)


if __name__=="__main__":
    unittest.main()
