"""EE MENTORSHIP - BAI 314 - CL.1: EXACT FIRST-ORDER SENSOR RAMP FILTER.

BUOC 1 - HOP CONG CU
  Buffered sensor frontend: tau*dy/dt+y=u, u(t)=u0+s*t trong interval dt.
    h=1-exp(-dt/tau)
    y_new=y_old+(u0-y_old)*h+s*(dt-tau*h)
  Dung -expm1(-dt/tau) cho h. CK current pulse cho u=V0-I*R-I*t/C.
  Filter ban dau settled at V0; sau step:
    y(t)=b+s*t-s*tau+A*exp(-t/tau)
    b=V0-I*R, s=-I/C, A=I*R+s*tau
  Du transient da tat, ramp van co lag -s*tau. Day la analog LPF surrogate,
  KHONG mo phong rieng switched-capacitor SAR acquisition circuit.

BUOC 2 - BAI TOAN TU LAM
  C40mF, R.5ohm, tau3ms: khi fit late ramp ma bo filter, R_hat se
  giam tau/C=0.075ohm (neu current calibration exact). Tu derive equation.

BUOC 3 - PHONG VE
  Ideal buffer khong load test capacitor, no extra poles/slew/current limit,
  no tau drift. ADC CK16-bit va bounded noise, common offset sau filter.
  generate_filtered tao100 samples1..100ms; khong physical stimulus.
  CPU/RAM O(samples), exact ramp propagation chi cho model khai bao.

BUOC 4 - KIEM CHUNG VA GIT
  Test analytic step/ramp, interval subdivision va invalid-state atomicity.
  Source RC settling concepts: https://www.analog.com/en/resources/analog-dialogue/articles/front-end-amp-and-rc-filter-design.html
"""

import math
import random
from pulse_edge_capacitor_measurement import PulsePlant,PulseData,ADC_LSB,adc_voltage


class RampFilter:
    def __init__(self,tau=0.003,voltage=3.3):
        if not all(math.isfinite(v) for v in (tau,voltage)) or not 0<tau<=0.1 or not 0<=voltage<=5:
            raise ValueError("Invalid frontend tau/voltage")
        self.tau,self.voltage=tau,voltage

    def advance(self,input_start,slope,dt):
        if not all(math.isfinite(v) for v in (input_start,slope,dt)) or not 0<dt<=0.1:
            raise ValueError("Finite ramp and interval in (0,0.1] required")
        h=-math.expm1(-dt/self.tau)
        voltage=self.voltage+(input_start-self.voltage)*h+slope*(dt-self.tau*h)
        if not math.isfinite(voltage) or not 0<=voltage<=5:
            raise ValueError("Frontend output outside teaching voltage range")
        self.voltage=voltage
        return voltage


def generate_filtered(capacitance=0.040,esr=0.5,*,tau=0.003,actual_current=0.0996,
                      noise_bound=0.0001,offset=0.001,seed=314):
    if not all(math.isfinite(v) for v in (actual_current,noise_bound,offset)):
        raise ValueError("Finite instrument parameters required")
    if not 0<actual_current<=1 or not 0<=noise_bound<=0.01 or abs(offset)>0.01:
        raise ValueError("Instrument parameters outside teaching bounds")
    plant=PulsePlant(capacitance,esr)
    frontend=RampFilter(tau,plant.voltage)
    rng=random.Random(seed)
    def measure(value):
        return adc_voltage(value+offset+rng.uniform(-noise_bound,noise_bound))
    pre=measure(frontend.voltage)
    samples=[]
    for k in range(1,101):
        value=frontend.advance(plant.terminal(actual_current),-actual_current/capacitance,0.001)
        plant.advance(actual_current,0.001)
        samples.append((k*0.001,measure(value)))
    return PulseData(0.1,pre,tuple(samples),noise_bound+ADC_LSB/2)


if __name__=="__main__":
    print(f"CL.1: filtered samples={len(generate_filtered().samples)}, tau=3 ms")
