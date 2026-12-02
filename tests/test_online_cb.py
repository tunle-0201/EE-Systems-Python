"""CB: independent batch identity, excitation, change detection and holdout."""

import math
from pathlib import Path
import random
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                      "08_Robotics_Autonomous_Driving_and_Control"))
from ident_edge_arx_least_squares import solve3
from ident_edge_delay_model_selection import free_run_rms
from online_edge_recursive_least_squares import RecursiveLS,positive_definite
from online_edge_excitation_model_gate import ExcitationWindow,to_model
from online_edge_residual_cusum import ResidualCUSUM
from online_edge_actuator_drift_capstone import generate_stream,track


class RLSTests(unittest.TestCase):
    def check_weighted_batch(self,forgetting):
        rng=random.Random(274)
        initial=(0.7,0.08,0.01)
        p0=12.0
        samples=[((rng.uniform(-1,1),rng.uniform(-1,1),1),rng.uniform(-1,1))
                 for _ in range(80)]
        estimator=RecursiveLS(initial,forgetting,p0)
        prior_weight=forgetting**len(samples)/p0
        matrix=[[prior_weight*float(i==j) for j in range(3)] for i in range(3)]
        rhs=[prior_weight*v for v in initial]
        for n,(phi,target) in enumerate(samples):
            weight=forgetting**(len(samples)-1-n)
            for i in range(3):
                rhs[i]+=weight*phi[i]*target
                for j in range(3):
                    matrix[i][j]+=weight*phi[i]*phi[j]
            old_prediction=sum(a*b for a,b in zip(phi,estimator.theta))
            residual=estimator.update(phi,target)
            self.assertAlmostEqual(residual,target-old_prediction)
        expected=solve3(matrix,rhs)
        for actual,wanted in zip(estimator.theta,expected):
            self.assertAlmostEqual(actual,wanted,places=11)
        # P should equal inverse weighted information, not only theta match.
        for j in range(3):
            column=solve3(matrix,[float(i==j) for i in range(3)])
            for i in range(3):
                self.assertAlmostEqual(estimator.p[i][j],column[i],places=11)

    def test_no_forgetting_matches_batch_ridge(self):
        self.check_weighted_batch(1.0)

    def test_forgetting_matches_exponentially_weighted_batch(self):
        self.check_weighted_batch(0.97)

    def test_invalid_update_preserves_state(self):
        estimator=RecursiveLS()
        before=(estimator.theta,estimator.p)
        for phi,target in (((0,1),0),((0,math.nan,1),0),((0,1,1),math.inf),
                           ((1e308,1e308,1),1)):
            with self.assertRaises(ValueError):
                estimator.update(phi,target)
            self.assertEqual((estimator.theta,estimator.p),before)

    def test_invalid_priors(self):
        for kwargs in ({"theta":(1,2)},{"theta":(1,2,math.nan)},{"p0":0},
                       {"p0":math.inf},{"forgetting":0.5},{"forgetting":1.01}):
            with self.assertRaises(ValueError):
                RecursiveLS(**kwargs)

    def test_zero_regressor_does_not_change_parameters(self):
        estimator=RecursiveLS(forgetting=0.99)
        before=estimator.theta
        estimator.update((0,0,0),1)
        self.assertEqual(estimator.theta,before)
        self.assertAlmostEqual(estimator.p[0][0],100/0.99)
        positive_definite(estimator.p)


class GateTests(unittest.TestCase):
    def test_known_diagonal_gram_and_warmup(self):
        window=ExcitationWindow(4)
        for phi in ((1,0,1),(0,1,1),(-1,0,1)):
            window.append(phi)
            self.assertFalse(window.ready())
        window.append((0,-1,1))
        self.assertAlmostEqual(window.condition(),2)
        self.assertTrue(window.ready())

    def test_constant_and_dependent_inputs_rejected(self):
        for samples in ([(0.3,0.6,1)]*8,[(v,2*v,1) for v in range(-4,4)]):
            window=ExcitationWindow(8)
            for phi in samples:
                window.append(phi)
            self.assertFalse(window.ready())

    def test_rollover_eventually_rejects_no_excitation(self):
        window=ExcitationWindow(4)
        for phi in ((1,0,1),(0,1,1),(-1,0,1),(0,-1,1)):
            window.append(phi)
        self.assertTrue(window.ready())
        for _ in range(4):
            window.append((0,0,1))
        self.assertEqual(len(window.samples),4)
        self.assertFalse(window.ready())

    def test_condition_threshold_rejects_near_dependent_features(self):
        window=ExcitationWindow(4,max_condition=100)
        for phi in ((1,0,1),(0,0.01,1),(-1,0,1),(0,-0.01,1)):
            window.append(phi)
        self.assertGreater(window.condition(),100)
        self.assertFalse(window.ready())

    def test_gate_validates_before_appending(self):
        window=ExcitationWindow(4)
        for phi in ((1,2),(1,math.nan,1),(11,0,1)):
            with self.assertRaises(ValueError):
                window.append(phi)
        self.assertEqual(len(window.samples),0)
        for kwargs in ({"size":3},{"size":4097},{"max_condition":0}):
            with self.assertRaises(ValueError):
                ExcitationWindow(**kwargs)

    def test_model_units_and_physical_publication_bounds(self):
        a=math.exp(-0.001/0.035)
        model=to_model((a,0.65*(1-a),0.02*(1-a)))
        self.assertAlmostEqual(model.gain,0.65)
        self.assertAlmostEqual(model.tau,0.035)
        self.assertAlmostEqual(model.sensor_bias,0.0002)
        for theta in ((1.1,0.1,0),(a,2*(1-a),0),(a,0.65*(1-a),1),
                      (0.9999,0.0001,0)):
            with self.assertRaises(ValueError):
                to_model(theta)


class CUSUMTests(unittest.TestCase):
    def test_positive_and_negative_shift_have_same_threshold_tick(self):
        for sign in (-1,1):
            detector=ResidualCUSUM(mean=0.1,sigma=2,threshold=3)
            self.assertEqual([detector.update(0.1+2*sign) for _ in range(6)],
                             [False]*5+[True])

    def test_subreference_alternating_samples_do_not_accumulate(self):
        detector=ResidualCUSUM(sigma=1)
        for k in range(100):
            self.assertFalse(detector.update(0.4*(-1)**k))
        self.assertEqual((detector.upper,detector.lower),(0,0))

    def test_alarm_latches_after_residual_returns_to_zero(self):
        detector=ResidualCUSUM(sigma=1,threshold=3)
        self.assertTrue(detector.update(4))
        for _ in range(100):
            self.assertTrue(detector.update(0))
        self.assertEqual((detector.upper,detector.lower),(0,0))

    def test_invalid_residual_is_atomic_and_parameters_rejected(self):
        detector=ResidualCUSUM()
        detector.update(1e-6)
        before=(detector.upper,detector.lower,detector.alarm)
        for residual in (math.nan,math.inf,1e308):
            with self.assertRaises(ValueError):
                detector.update(residual)
            self.assertEqual((detector.upper,detector.lower,detector.alarm),before)
        for kwargs in ({"sigma":0},{"threshold":-1},{"reference":0},{"mean":math.nan}):
            with self.assertRaises(ValueError):
                ResidualCUSUM(**kwargs)


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.commands,cls.observations=generate_stream()
        cls.result=track(cls.commands,cls.observations)

    def test_drift_tracking_and_reserved_sine_free_run(self):
        result=self.result
        self.assertIsNotNone(result.first_alarm)
        self.assertGreaterEqual(result.first_alarm,3500)  # no pre-change alarm in this fixture
        self.assertLess(result.first_alarm,3600)
        self.assertGreater(result.updates,5000)
        self.assertAlmostEqual(result.forgetting.gain,0.65,delta=0.01)
        self.assertAlmostEqual(result.forgetting.tau,0.035,delta=0.002)
        self.assertAlmostEqual(result.forgetting.sensor_bias,0.0002,delta=2e-6)
        scores=[free_run_rms(model,self.commands,self.observations,7000,8500)
                for model in (result.baseline,result.full_history,result.forgetting)]
        self.assertLess(scores[2],1e-5)
        self.assertLess(scores[2],min(scores[:2])/10)

    def test_unread_holdout_cannot_change_models_or_alarm(self):
        commands=self.commands[:7000]+[math.nan]*1500
        observations=self.observations[:7001]+[math.nan]*1500
        self.assertEqual(track(commands,observations),self.result)

    def test_stream_invalid_lengths_or_parameters(self):
        for change,noise in ((0,0),(7000,0),(3500,-1)):
            with self.assertRaises(ValueError):
                generate_stream(change,noise)
        with self.assertRaises(ValueError):
            track([0]*6999,[0]*7000)


if __name__=="__main__":
    unittest.main()
