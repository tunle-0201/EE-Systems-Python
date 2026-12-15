"""EE MENTORSHIP - BAI 323 - CN.2: JOINT VOLTAGE/TIME TAU BOUNDS.

BUOC 1 - HOP CONG CU
  Reuse CM voltage bounds: A=Vpre-Vfinal, d=y-Vfinal, u=voltage bound.
    q_low=(d-2u)/(A+2u); q_high=(d+2u)/(A-2u)
  For q=exp(-t/tau), tau=-t/log(q) grows with BOTH t and q in (0,1).
  Therefore each sample gives:
    tau_low  = -time_low/log(q_low), or0 if q_low<=0
    tau_high = -time_high/log(q_high), or infinity if q_high>=1
  Intersect all intervals. Zero timing budget reduces to CM algorithm.

BUOC 2 - BAI TOAN TU LAM
  Compare exact tags with tags shifted by a shared trigger error. Derive
  why time_low pairs with q_low. Does a wider budget give more precision?

BUOC 3 - PHONG VE
  Outer enclosure only: shared edge/clock/voltage errors are correlated.
  Relaxing them per sample can keep an incompatible model, never proves
  one-pole truth. Invalid/unresolved timing or empty tau intersection
  raises ValueError. Hard-bound assumptions, no confidence probability or
  directed rounding proof. CPU/RAM O(N) including validated time windows.

BUOC 4 - KIEM CHUNG VA GIT
  Compare CM at zero timing error; sweep injected clock/edge/noise errors.
  Step model: https://www.analog.com/en/resources/design-notes/settling-time-calculator-tutorial.html
"""

import math
from cal_edge_tau_feasibility_bounds import TauBounds
from timecal_edge_timestamp_windows import time_windows


def timed_tau_bounds(capture):
    windows = time_windows(capture)
    data = capture.data
    amplitude = data.pre_voltage-data.final_voltage
    error = 2*data.voltage_error_bound
    low, high = 0.0, math.inf
    for (time_low, time_high), (_, voltage) in zip(windows, data.samples):
        difference = voltage-data.final_voltage
        q_low = (difference-error)/(amplitude+error)
        q_high = (difference+error)/(amplitude-error)
        if q_low >= 1 or q_high <= 0 or q_low > q_high:
            raise ValueError("Observation incompatible with positive decay")
        sample_low = 0.0 if q_low <= 0 else -time_low/math.log(q_low)
        sample_high = math.inf if q_high >= 1 else -time_high/math.log(q_high)
        low, high = max(low, sample_low), min(high, sample_high)
        if low > high:
            raise ValueError("No tau matches voltage and timing bounds")
    if not 0 < low <= high <= 0.1 or not math.isfinite(high):
        raise ValueError("Cannot resolve bounded tau in teaching domain")
    return TauBounds(low, high, len(windows))


if __name__ == "__main__":
    from timecal_edge_timestamp_windows import generate_tagged
    print(f"CN.2: {timed_tau_bounds(generate_tagged())}")
