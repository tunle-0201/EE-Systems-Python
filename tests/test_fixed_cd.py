"""CD: exact rounding/word boundaries, rational PI reference and ADC loop."""

from fractions import Fraction
import math
from pathlib import Path
import random
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"EE_Mentorship"/
                      "08_Robotics_Autonomous_Driving_and_Control"))
from fixed_edge_signed_q_arithmetic import (
    QFormat,SIGNAL,checked,saturate,round_ratio,rescale)
from fixed_edge_wide_integral_pi import FixedPI
from fixed_edge_bipolar_adc_feedback import BipolarADC,encode_error
from fixed_edge_quantized_servo_capstone import run,simulate
from ident_edge_arx_least_squares import ARXModel


class ArithmeticTests(unittest.TestCase):
    def test_signed_half_ties_are_away_from_zero(self):
        for numerator,expected in ((1,1),(-1,-1),(3,2),(-3,-2),(0,0),(2,1),(-2,-1)):
            self.assertEqual(round_ratio(numerator,2),expected)
        self.assertEqual(round_ratio(4,3),1)
        self.assertEqual(round_ratio(-4,3),-1)

    def test_full_scale_asymmetry_and_decode_boundaries(self):
        positive=SIGNAL.encode(1.0)
        negative=SIGNAL.encode(-1.0)
        self.assertEqual((positive.code,positive.clipped),(32767,True))
        self.assertEqual((negative.code,negative.clipped),(-32768,False))
        self.assertEqual(SIGNAL.decode(-32768),-1)
        self.assertEqual(SIGNAL.decode(32767),1-2**-15)

    def test_unsaturated_quantization_error_is_at_most_half_lsb(self):
        rng=random.Random(282)
        for _ in range(300):
            value=rng.uniform(-0.99,0.99)
            sample=SIGNAL.encode(value)
            self.assertFalse(sample.clipped)
            self.assertLessEqual(abs(SIGNAL.decode(sample.code)-value),2**-16)

    def test_rescale_ties_and_identity(self):
        self.assertEqual(rescale(-2048,12),-1)
        self.assertEqual(rescale(2048,12),1)
        self.assertEqual(rescale(-2047,12),0)
        self.assertEqual(rescale(-123,0),-123)

    def test_checked_overflow_and_saturation_do_not_wrap(self):
        self.assertEqual(checked(32767,16),32767)
        self.assertEqual(saturate(32768,16).code,32767)
        self.assertEqual(saturate(-32769,16).code,-32768)
        for value,bits in ((32768,16),(-32769,16),(2**63,64)):
            with self.assertRaises(OverflowError):
                checked(value,bits)

    def test_invalid_formats_codes_and_ratios(self):
        for args in ((1,0),(16,16),(65,15),(16,-1)):
            with self.assertRaises(ValueError):
                QFormat(*args)
        for value in (math.nan,math.inf):
            with self.assertRaises(ValueError):
                SIGNAL.encode(value)
        for value in (1.2,True):
            with self.assertRaises(ValueError):
                checked(value,16)
        with self.assertRaises(ValueError):
            round_ratio(1,0)
        with self.assertRaises(ValueError):
            rescale(1,-1)


class FixedPITests(unittest.TestCase):
    def test_coefficients_and_effective_integral_gain(self):
        controller=FixedPI()
        self.assertEqual((controller.kp_code,controller.ki_dt_code),(4096,205))
        self.assertEqual(controller.ki_dt_code/4096/0.001,50.048828125)

    def test_wide_integral_retains_sub_lsb_increments_both_signs(self):
        for sign in (-1,1):
            controller=FixedPI(kp=0)
            for _ in range(100):
                output=controller.step(sign)
            self.assertEqual(controller.integral,sign*20500)
            self.assertEqual(output.code,sign*5)
            self.assertFalse(output.limited)
            # Rounding each increment to F15 would discard it permanently.
            self.assertEqual(round_ratio(sign*205,4096),0)

    def test_matches_exact_rational_pi_on_unsaturated_sequence(self):
        rng=random.Random(283)
        controller=FixedPI()
        integral=Fraction(0)
        for _ in range(100):
            error=rng.randrange(-1000,1001)
            integral+=Fraction(205,4096)*error
            raw=error+integral
            magnitude=math.floor(abs(raw)+Fraction(1,2))
            expected=-magnitude if raw<0 else magnitude
            output=controller.step(error)
            self.assertEqual(output.code,expected)
            self.assertEqual(Fraction(controller.integral,4096),integral)
            self.assertFalse(output.limited)

    def test_anti_windup_prevents_integrator_growth_under_clipping(self):
        for error,expected in ((32767,32767),(-32768,-32768)):
            controller=FixedPI(kp=2)
            for _ in range(100):
                result=controller.step(error)
                self.assertEqual(result.code,expected)
                self.assertTrue(result.limited)
            self.assertEqual(controller.integral,0)
            self.assertEqual(controller.step(0).code,0)

    def test_invalid_input_and_corrupt_integral_rejected_atomically(self):
        controller=FixedPI()
        controller.step(100)
        before=controller.integral
        for error in (32768,-32769,math.nan,1.0):
            with self.assertRaises((ValueError,OverflowError)):
                controller.step(error)
            self.assertEqual(controller.integral,before)
        controller.integral=2**31
        with self.assertRaises(OverflowError):
            controller.step(0)
        self.assertEqual(controller.integral,2**31)

    def test_bad_coefficients_rejected_instead_of_silently_clipped(self):
        for kwargs in ({"kp":8},{"ki":1e-8},{"ki":1e6},{"dt":0.02},{"kp":-1}):
            with self.assertRaises(ValueError):
                FixedPI(**kwargs)


class FeedbackTests(unittest.TestCase):
    def test_adc_lsb_zero_calibration_and_exact_code_steps(self):
        adc=BipolarADC()
        self.assertEqual(adc.lsb,5.859375e-6)
        zero=adc.read(0,bias=0.0002)
        self.assertEqual(zero.code,2082)
        self.assertEqual(adc.decode(zero.code,zero.code),0)
        sample=adc.read(10*adc.lsb,bias=0.0002)
        self.assertEqual(sample.code-zero.code,10)
        self.assertAlmostEqual(adc.decode(sample.code,zero.code),10*adc.lsb)

    def test_adc_rounding_error_bound_without_clipping(self):
        adc=BipolarADC()
        for k in range(-199,200):
            velocity=k*0.00005
            reading=adc.read(velocity)
            self.assertFalse(reading.clipped)
            decoded=adc.decode(reading.code,adc.midpoint)
            self.assertLessEqual(abs(decoded-velocity),adc.lsb/2+1e-17)

    def test_adc_rail_clipping_and_invalid_input(self):
        adc=BipolarADC()
        self.assertEqual((adc.read(0.1).code,adc.read(0.1).clipped),(4095,True))
        self.assertEqual((adc.read(-0.1).code,adc.read(-0.1).clipped),(0,True))
        for code in (-1,4096,1.5):
            with self.assertRaises(ValueError):
                adc.decode(code,adc.midpoint)
        with self.assertRaises(ValueError):
            adc.read(math.nan)
        with self.assertRaises(ValueError):
            BipolarADC(bits=1)

    def test_wide_error_subtraction_saturates_instead_of_wrapping(self):
        positive=encode_error(0.009,-0.009)
        negative=encode_error(-0.009,0.009)
        self.assertEqual(positive.code,32767)
        self.assertEqual(negative.code,-32768)
        self.assertTrue(positive.difference_clipped)
        self.assertFalse(positive.signal_clipped)
        self.assertTrue(encode_error(0.02,0).signal_clipped)


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results=run()

    def test_float_fixed_adc_comparison_both_transport_delays(self):
        self.assertEqual(len(self.results),6)
        for delay in (7,12):
            modes={result.mode:result for result in self.results if result.delay==delay}
            self.assertLess(modes["float"].rms,1e-12)
            self.assertLess(modes["fixed"].rms,4e-7)
            self.assertGreater(modes["adc"].rms,modes["fixed"].rms)
            self.assertLess(modes["adc"].rms,1e-5)
            self.assertGreater(modes["adc"].ripple_pp,0)
            for result in modes.values():
                self.assertEqual(result.limited_ticks,0)
                self.assertEqual(result.clipping_ticks,0)
                self.assertLess(result.command_peak,0.01)

    def test_bit_bounded_simulation_is_deterministic(self):
        self.assertEqual(run(),self.results)

    def test_rejects_unknown_mode_offset_model_and_wrong_sample_time(self):
        model=ARXModel(0.95,0.04,0,7,0.001)
        with self.assertRaises(ValueError):
            simulate(model,"unknown")
        with self.assertRaises(ValueError):
            simulate(ARXModel(0.95,0.04,1e-6,7,0.001),"fixed")
        with self.assertRaises(ValueError):
            simulate(ARXModel(0.95,0.04,0,7,0.002),"fixed")


if __name__=="__main__":
    unittest.main()
