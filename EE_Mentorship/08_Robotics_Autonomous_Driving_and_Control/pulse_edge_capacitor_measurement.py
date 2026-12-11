"""EE MENTORSHIP - BAI 310 - CK.1: CONSTANT-CURRENT CAPACITOR PULSE TEST.

BUOC 1 - HOP CONG CU
  Ideal C noi tiep R_ESR, known positive DISCHARGE current I:
    Vc(t)=V0-I*t/C; Vloaded(t)=V0-I*R-I*t/C
  Open-circuit voltage truoc pulse=V0. Step drop chua thong tin ESR,
  slope loaded voltage chua thong tin C. PulsePlant terminal(I) khong doi
  state; advance(I,dt) tich phan exact constant-current capacitor.
  generate() tao40 samples 1..40ms, nominal I=.100 A, actual=.0996 A;
  ideal16-bit ADC range4.096V, LSB62.5uV, uniform bounded noise100uV.
  ADC constant offset1mV chung cho pre/loaded cancels trong differences.

BUOC 2 - BAI TOAN TU LAM
  C40mF/R.5ohm/I.1A: tinh step50mV va droop100mV trong40ms. Tu chon
  pulse duration sao cho du voltage span ma khong ra khoi operating range.

BUOC 3 - PHONG VE
  Offline synthetic experiment, KHONG command current source/hardware.
  No ESL, settling, dielectric absorption/leakage, compliance/gain error,
  timestamp uncertainty hay offset drift. ADC rail sample bi reject.
  Nominal-vs-actual current uncertainty phai xu ly khi infer C/ESR.
  CPU/RAM O(samples); teaching parameters khong la rating cua part nao.

BUOC 4 - KIEM CHUNG VA GIT
  Test exact pulse physics, ADC bounds/rails va deterministic experiment.
  Source measurement concepts: https://www.ti.com/lit/an/sdaa084/sdaa084.pdf
"""

from dataclasses import dataclass
import math
import random
from fixed_edge_signed_q_arithmetic import round_ratio

ADC_LSB=4.096/65536


class PulsePlant:
    def __init__(self,capacitance=0.040,esr=0.5,voltage=3.3):
        if not all(math.isfinite(v) for v in (capacitance,esr,voltage)):
            raise ValueError("Finite plant parameters required")
        if not 0.001<=capacitance<=1 or not 0<=esr<=10 or not 0<voltage<=4:
            raise ValueError("Pulse plant parameters outside teaching bounds")
        self.capacitance,self.esr,self.voltage=capacitance,esr,voltage

    def terminal(self,current):
        if not math.isfinite(current) or not 0<=current<=1:
            raise ValueError("Discharge current must be 0..1 A")
        voltage=self.voltage-current*self.esr
        if voltage<0:
            raise ValueError("Current source compliance violated in model")
        return voltage

    def advance(self,current,dt):
        self.terminal(current)
        if not math.isfinite(dt) or not 0<dt<=0.1:
            raise ValueError("Pulse interval must be in (0,0.1] s")
        voltage=self.voltage-current*dt/self.capacitance
        if voltage-current*self.esr<0:
            raise ValueError("Pulse would exhaust model operating range")
        self.voltage=voltage
        return self.terminal(current)


def adc_voltage(voltage):
    if not math.isfinite(voltage):
        raise ValueError("Finite ADC voltage required")
    numerator,denominator=(voltage/ADC_LSB).as_integer_ratio()
    code=round_ratio(numerator,denominator)
    if not 0<code<65535:
        raise ValueError("ADC rail sample cannot be used for identification")
    return code*ADC_LSB


@dataclass(frozen=True)
class PulseData:
    nominal_current: float
    pre_voltage: float
    samples: tuple[tuple[float,float],...]
    voltage_error_bound: float


def generate(capacitance=0.040,esr=0.5,*,actual_current=0.0996,nominal_current=0.100,
             noise_bound=0.0001,offset=0.001,seed=310):
    if not all(math.isfinite(v) for v in (actual_current,nominal_current,noise_bound,offset)):
        raise ValueError("Finite instrument parameters required")
    if not 0<actual_current<=1 or not 0<nominal_current<=1 or not 0<=noise_bound<=0.01 or abs(offset)>0.01:
        raise ValueError("Instrument parameters outside teaching bounds")
    plant=PulsePlant(capacitance,esr)
    rng=random.Random(seed)
    def measure(voltage):
        return adc_voltage(voltage+offset+rng.uniform(-noise_bound,noise_bound))
    pre=measure(plant.terminal(0))
    samples=tuple((k*0.001,measure(plant.advance(actual_current,0.001))) for k in range(1,41))
    return PulseData(nominal_current,pre,samples,noise_bound+ADC_LSB/2)


if __name__=="__main__":
    data=generate()
    print(f"CK.1: ADC LSB={ADC_LSB:.8f} V, loaded samples={len(data.samples)}, per-sample bound={data.voltage_error_bound:.8f} V")
