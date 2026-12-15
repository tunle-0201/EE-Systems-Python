"""EE MENTORSHIP - BAI 328 - CO.3: PHYSICAL-TIME C/ESR INTERVALS.

BUOC 1 - HOP CONG CU
  Late filtered pulse: y=Vpre-I*R-q*t+q*tau+remaining_transient, q=I/C.
  Let D=measured_pre-measured_v1, E=pre_error+loaded_error. Then:
    IR_low  = D-E-q_high*time1_high+q_low*tau_low
    IR_high = D+E-q_low*time1_low+q_high*tau_high
    C in [I_low/q_high, I_high/q_low]
    R in [max(0,IR_low/I_high), IR_high/I_low]
  Shared q in two products is relaxed to get an outer interval. Use CK
  classifier thresholds C_min32mF/R_max1ohm; overlap -> UNCERTAIN.

BUOC 2 - BAI TOAN TU LAM
  Check units q [V/s], q*tau [V], IR/I [ohm]. Why can a very small
  residual from fitting recorded tags still hide clock calibration error?

BUOC 3 - PHONG VE
  Tau bounds come from independent CN calibration, include true physical
  tau under that model, and remain stable through pulse. Shared-clock
  correlations may widen intervals but need no independence assumption.
  Current/model/voltage bounds and settled initial frontend still apply;
  no hardware certificate or directed-rounding proof. CPU/RAM O(N).

BUOC 4 - KIEM CHUNG VA GIT
  Zero pulse timing bounds reduce to CL health bounds; sweep true C/R,
  clock/edge/current/noise and ensure bounds contain declared truth.
"""

from afe_edge_settled_ramp_compensation import validate_tau
from pulse_edge_bounded_health_gate import HealthBounds
from pulsetime_edge_settled_slope import settled_slope


def timed_health_bounds(capture, *, tau_low=0.0028, tau_high=0.0032,
                        current_fraction=0.01, c_min_prior=0.020, r_max_prior=2.0):
    validate_tau(tau_low, tau_low, tau_high)
    slope = settled_slope(capture, tau_high=tau_high, current_fraction=current_fraction,
                          c_min_prior=c_min_prior, r_max_prior=r_max_prior)
    drop = capture.data.pre_voltage-slope.first_voltage
    error = capture.data.voltage_error_bound+slope.loaded_error
    low = drop-error-slope.q_high*slope.first_high+slope.q_low*tau_low
    high = drop+error-slope.q_low*slope.first_low+slope.q_high*tau_high
    if high < 0:
        raise ValueError("Timed pulse inconsistent with nonnegative ESR")
    return HealthBounds(slope.i_low/slope.q_high, slope.i_high/slope.q_low,
                        max(0, low/slope.i_high), high/slope.i_low)


if __name__ == "__main__":
    from pulsetime_edge_tagged_capture import generate_timed
    from pulse_edge_bounded_health_gate import classify
    result = timed_health_bounds(generate_timed())
    print(f"CO.3: {result}, health={classify(result)}")
