"""EE MENTORSHIP - BAI 316 - CL.3: TRANSIENT & TAU-BOUNDED C/ESR.

BUOC 1 - HOP CONG CU
  Prior MODEL limits: C>=20mF, ESR<=2ohm, I within nominal+/-1%,
  independent tau calibration[2.8,3.2]ms. Initial frontend settled at V0.
  Exponential amplitude |A|<=I_high*(R_max+tau_high/C_min).
  At first retained sample t1, transient_bound=|A|max*exp(-t1/tau_high).
  loaded error u=data.voltage_error_bound+transient_bound; pre error u0.
  First/last loaded dt,dv give q_low/high=(dv-/+2u)/dt, q=-s>0.
    D_y=Vpre-v1-dv*t1/dt; u_D=u0+u*(1+2*t1/dt)
    D_true in [D_y-u_D+q_low*tau_low, D_y+u_D+q_high*tau_high]
  Divide by current interval to get ESR bounds; C bounds as CK with u.

BUOC 2 - BAI TOAN TU LAM
  Derive sign cua q*tau correction. Thu tau interval rong hon; tai sao
  small line residual khong cho phep bo remaining transient/tau error?

BUOC 3 - PHONG VE
  Prior limits va independent tau interval la INPUT ASSUMPTIONS, khong
  suy tu noisy fit cua cung dataset. Bounds chi dung trong one-pole/linear
  pulse/exact-time/common-offset model. Khong directed-rounding proof
  hay hardware certificate. CPU/RAM O(samples), retained count bounded.

BUOC 4 - KIEM CHUNG VA GIT
  Test synthetic truth coverage trong tau/current/noise limits va reject
  unresolved slope. Source filter context: https://www.analog.com/en/resources/analog-dialogue/articles/front-end-amp-and-rc-filter-design.html
"""

import math
from pulse_edge_bounded_health_gate import HealthBounds
from afe_edge_settled_ramp_compensation import settled_data,validate_tau


def filtered_bounds(data,*,tau_low=0.0028,tau_high=0.0032,current_fraction=0.01,
                    c_min_prior=0.020,r_max_prior=2.0):
    validate_tau(tau_low,tau_low,tau_high)
    if not all(math.isfinite(v) for v in (current_fraction,c_min_prior,r_max_prior,data.voltage_error_bound)):
        raise ValueError("Finite calibration/prior bounds required")
    if not 0<=current_fraction<1 or c_min_prior<=0 or r_max_prior<0 or data.voltage_error_bound<0:
        raise ValueError("Invalid instrument/model bounds")
    selected=settled_data(data,tau_high)
    t1,v1=selected.samples[0]
    t2,v2=selected.samples[-1]
    dt,dv=t2-t1,v1-v2
    i_low=data.nominal_current*(1-current_fraction)
    i_high=data.nominal_current*(1+current_fraction)
    amplitude=i_high*(r_max_prior+tau_high/c_min_prior)
    transient=amplitude*math.exp(-t1/tau_high)
    u=data.voltage_error_bound+transient
    if dv<=2*u:
        raise ValueError("Filtered pulse cannot resolve discharge slope")
    q_low,q_high=(dv-2*u)/dt,(dv+2*u)/dt
    drop=data.pre_voltage-v1-dv*t1/dt
    uncertainty=data.voltage_error_bound+u*(1+2*t1/dt)
    d_low=drop-uncertainty+q_low*tau_low
    d_high=drop+uncertainty+q_high*tau_high
    if d_high<0:
        raise ValueError("Filtered pulse inconsistent with nonnegative ESR")
    return HealthBounds(i_low/q_high,i_high/q_low,max(0,d_low/i_high),d_high/i_low)


if __name__=="__main__":
    from afe_edge_exact_ramp_filter import generate_filtered
    print(f"CL.3: {filtered_bounds(generate_filtered())}")
