"""EE MENTORSHIP - BAI 327 - CO.2: SETTLED WINDOW & TIMED SLOPE BOUNDS.

BUOC 1 - HOP CONG CU
  Keep sample ONLY if physical time_low>=8*tau_high. For first/last retained
  windows [l1,h1],[l2,h2], voltage difference dv=v1-v2:
    dt_low=l2-h1; dt_high=h2-l1
    q_low=(dv-2u)/dt_high; q_high=(dv+2u)/dt_low; q=I/C>0
  Loaded error u includes voltage error plus remaining one-pole transient:
    transient <= I_high*(R_prior+tau_high/C_prior)*exp(-l1/tau_high)
  Use same global transient bound for both endpoints. Pre voltage error
  stays instrument-only; no current transient before pulse.

BUOC 2 - BAI TOAN TU LAM
  Compare selecting by tag>=8*tau_high with time_low>=8*tau_high. Derive
  the sign of each dt endpoint; why does smaller dt give larger slope?

BUOC 3 - PHONG VE
  Need>=5 retained samples, positive separated endpoint times and dv>2u.
  Prior C>=20mF/R<=2ohm and constant current within+/-1% are assumptions,
  not outputs of this noisy dataset. One-pole frontend starts settled;
  no time-varying current, leakage, ESL or tau drift. Timing/voltage
  correlations relaxed conservatively. CPU/RAM O(N) with bounded input.

BUOC 4 - KIEM CHUNG VA GIT
  Test settling boundary, endpoint separation and known physical slope.
  Filter context: https://www.analog.com/en/resources/analog-dialogue/articles/front-end-amp-and-rc-filter-design.html
"""

from dataclasses import dataclass
import math
from afe_edge_settled_ramp_compensation import validate_tau
from pulsetime_edge_tagged_capture import pulse_windows


@dataclass(frozen=True)
class TimedSlope:
    q_low: float
    q_high: float
    first_low: float
    first_high: float
    first_voltage: float
    loaded_error: float
    i_low: float
    i_high: float
    samples: int


def settled_slope(capture, *, tau_high=0.0032, current_fraction=0.01,
                  c_min_prior=0.020, r_max_prior=2.0):
    validate_tau(tau_high, tau_high, tau_high)
    if not all(math.isfinite(v) for v in (current_fraction, c_min_prior, r_max_prior)):
        raise ValueError("Finite current/model bounds required")
    if not 0 <= current_fraction < 1 or c_min_prior <= 0 or r_max_prior < 0:
        raise ValueError("Invalid current/model bounds")
    data = capture.data
    windows = pulse_windows(capture)
    selected = tuple((low, high, voltage) for (low, high), (_, voltage)
                     in zip(windows, data.samples) if low >= 8*tau_high)
    if len(selected) < 5:
        raise ValueError("Need at least5 samples guaranteed past settling window")
    l1, h1, v1 = selected[0]
    l2, h2, v2 = selected[-1]
    dt_low, dt_high = l2-h1, h2-l1
    i_low = data.nominal_current*(1-current_fraction)
    i_high = data.nominal_current*(1+current_fraction)
    transient = i_high*(r_max_prior+tau_high/c_min_prior)*math.exp(-l1/tau_high)
    u = data.voltage_error_bound+transient
    dv = v1-v2
    if dt_low < 1e-6 or dv <= 2*u:
        raise ValueError("Cannot resolve timed discharge slope")
    return TimedSlope((dv-2*u)/dt_high, (dv+2*u)/dt_low, l1, h1, v1, u,
                      i_low, i_high, len(selected))


if __name__ == "__main__":
    from pulsetime_edge_tagged_capture import generate_timed
    print(f"CO.2: {settled_slope(generate_timed())}")
