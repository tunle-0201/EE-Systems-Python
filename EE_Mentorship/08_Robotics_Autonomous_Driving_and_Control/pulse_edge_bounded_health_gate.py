"""EE MENTORSHIP - BAI 312 - CK.3: INSTRUMENT-BOUNDED C/ESR INTERVALS.

BUOC 1 - HOP CONG CU
  Lay first/last loaded samples (t1,v1),(t2,v2), dt=t2-t1, dv=v1-v2.
  Voltage error moi sample trong +/-u, current trong I_nom*(1+/-fraction):
    C_low=I_low*dt/(dv+2u); C_high=I_high*dt/(dv-2u)
  Require dv>2u. Extrapolated pulse drop D=Vpre-v1-dv*t1/dt.
    u_D=2u*(1+t1/dt)
    R_low=max(0,(D-u_D)/I_high); R_high=(D+u_D)/I_low
  Require D+u_D>=0. Common constant offset cancels trong D va dv.
  classify: PASS khi C_low>=C_min va R_high<=R_max; FAIL khi C_high<C_min
  hoac R_low>R_max; truong hop con lai UNCERTAIN, khong auto-pass.

BUOC 2 - BAI TOAN TU LAM
  Tai sao bounds dung endpoints/current limits, khong lay line RMS lam
  calibration bound? Doi u, I uncertainty va pulse span de thay interval width.

BUOC 3 - PHONG VE
  Interval chi bao true parameters khi ideal line, exact timestamps va
  declared deterministic error bounds dung; khong statistical confidence.
  ADC offset drift/gain, settling/ESL/leakage va current variation chua
  model. Float arithmetic khong directed-rounding interval proof.
  Thresholds C_min32mF/R_max1ohm la teaching policy, khong datasheet rating.

BUOC 4 - KIEM CHUNG VA GIT
  Test known truth coverage, current uncertainty, ambiguity va invalid span.
  Source instrument concepts: https://www.ti.com/lit/an/sdaa084/sdaa084.pdf
"""

from dataclasses import dataclass
import math
from pulse_edge_capacitance_esr_fit import validate


@dataclass(frozen=True)
class HealthBounds:
    c_low: float
    c_high: float
    r_low: float
    r_high: float


def bounds(data,current_fraction=0.01):
    samples=validate(data)
    u=data.voltage_error_bound
    if not math.isfinite(u) or u<0 or not math.isfinite(current_fraction) or not 0<=current_fraction<1:
        raise ValueError("Invalid deterministic instrument error bounds")
    t1,v1=samples[0]
    t2,v2=samples[-1]
    dt,dv=t2-t1,v1-v2
    if dv<=2*u:
        raise ValueError("Voltage span cannot resolve capacitance within error bound")
    i_low=data.nominal_current*(1-current_fraction)
    i_high=data.nominal_current*(1+current_fraction)
    drop=data.pre_voltage-v1-dv*t1/dt
    uncertainty=2*u*(1+t1/dt)
    if drop+uncertainty<0:
        raise ValueError("Pulse is inconsistent with nonnegative ESR")
    return HealthBounds(i_low*dt/(dv+2*u),i_high*dt/(dv-2*u),
                        max(0,(drop-uncertainty)/i_high),(drop+uncertainty)/i_low)


def classify(interval,c_min=0.032,r_max=1.0):
    values=(interval.c_low,interval.c_high,interval.r_low,interval.r_high,c_min,r_max)
    if not all(math.isfinite(v) for v in values) or not (0<interval.c_low<=interval.c_high
            and 0<=interval.r_low<=interval.r_high and c_min>0 and r_max>=0):
        raise ValueError("Invalid health intervals or thresholds")
    if interval.c_low>=c_min and interval.r_high<=r_max:
        return "PASS"
    if interval.c_high<c_min or interval.r_low>r_max:
        return "FAIL"
    return "UNCERTAIN"


if __name__=="__main__":
    from pulse_edge_capacitor_measurement import generate
    result=bounds(generate())
    print(f"CK.3: {result}, health={classify(result)}")
