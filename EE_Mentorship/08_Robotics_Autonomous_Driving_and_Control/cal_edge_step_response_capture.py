"""EE MENTORSHIP - BAI 318 - CM.1: INDEPENDENT SENSOR STEP CALIBRATION.

BUOC 1 - HOP CONG CU
  Apply known electrical step to SENSOR input, separate from CK capacitor
  discharge. Before3.3V -> final3.0V; ideal one-pole response:
    y(t)=Vfinal+(Vbefore-Vfinal)*exp(-t/tau)
  Capture pre/final settled levels plus15 samples1..15ms. Reuse CL exact
  RampFilter voi slope0. ADC16-bit/4.096V, bounded noise100uV, common
  offset1mV. Per-voltage bound=u=noise+halfLSB. Ratios of voltage
  differences cancel common constant offset, not ADC gain drift/extra poles.

BUOC 2 - BAI TOAN TU LAM
  Tu tinh response at1tau,3tau. Tai sao final settled level phai do rieng,
  khong dung last15ms sample nhu no da settle chinh xac?

BUOC 3 - PHONG VE
  Offline synthetic step, no hardware stimulus. final level assumes a
  separate fully settled acquisition. Optional slow mixture creates
  model mismatch, khong phai hai cascaded poles. No timing uncertainty,
  output slew limit, reference drift hay saturation. CPU/RAM O(samples).

BUOC 4 - KIEM CHUNG VA GIT
  Test exact exponential, independent level capture va reproducibility.
  Source: https://www.analog.com/en/resources/design-notes/settling-time-calculator-tutorial.html
"""

from dataclasses import dataclass
import math
import random
from afe_edge_exact_ramp_filter import RampFilter
from pulse_edge_capacitor_measurement import ADC_LSB,adc_voltage


@dataclass(frozen=True)
class StepData:
    pre_voltage: float
    final_voltage: float
    samples: tuple[tuple[float,float],...]
    voltage_error_bound: float


def generate_step(tau=0.003,*,noise_bound=0.0001,offset=0.001,slow_fraction=0.0,
                  slow_tau=0.012,seed=318):
    if not all(math.isfinite(v) for v in (noise_bound,offset,slow_fraction)):
        raise ValueError("Finite calibration parameters required")
    if not 0<=noise_bound<=0.01 or abs(offset)>0.01 or not 0<=slow_fraction<=0.5:
        raise ValueError("Calibration parameters outside bounds")
    fast,slow=RampFilter(tau,3.3),RampFilter(slow_tau,3.3)
    rng=random.Random(seed)
    def measure(voltage):
        return adc_voltage(voltage+offset+rng.uniform(-noise_bound,noise_bound))
    pre,final=measure(3.3),measure(3.0)
    samples=[]
    for k in range(1,16):
        fast_value=fast.advance(3.0,0,0.001)
        slow_value=slow.advance(3.0,0,0.001)
        value=(1-slow_fraction)*fast_value+slow_fraction*slow_value
        samples.append((k*0.001,measure(value)))
    return StepData(pre,final,tuple(samples),noise_bound+ADC_LSB/2)


if __name__=="__main__":
    data=generate_step()
    print(f"CM.1: samples={len(data.samples)}, pre={data.pre_voltage:.7f}, final={data.final_voltage:.7f} V")
