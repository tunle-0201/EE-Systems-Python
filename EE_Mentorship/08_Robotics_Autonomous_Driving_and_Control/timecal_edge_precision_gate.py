"""EE MENTORSHIP - BAI 324 - CN.3: CALIBRATION PRECISION POLICY.

BUOC 1 - HOP CONG CU
  A nonempty interval can be too wide for useful compensation. Define:
    relative_width = (tau_high-tau_low)/tau_midpoint
  Teaching policy: relative_width <=0.05 permits downstream measurement;
  wider interval -> TIMING_UNRESOLVED, empty/invalid -> CALIBRATION_REJECTED.
  READY is permission to evaluate, not a capacitor PASS or hardware claim.
  5% is configurable exercise policy, not a device standard or guarantee.

BUOC 2 - BAI TOAN TU LAM
  Compare [2.99,3.01]ms and [2.8,3.2]ms. Calculate relative width, then
  choose a policy from the downstream error budget before reading results.

BUOC 3 - PHONG VE
  Do not replace a wide interval by a good-looking point fit. Reacquire
  with improved independent timing evidence instead of hiding uncertainty.
  The unresolved label covers the joint voltage/timing precision budget;
  it does not diagnose which instrument caused the loss of precision.
  CPU/RAM O(N) in calibration; gate output stores O(1) diagnostic state.

BUOC 4 - KIEM CHUNG VA GIT
  Test inclusive threshold, invalid policies and separate failure states.
"""

from dataclasses import dataclass
import math
from cal_edge_tau_feasibility_bounds import TauBounds
from timecal_edge_tau_time_bounds import timed_tau_bounds


@dataclass(frozen=True)
class CalibrationGate:
    status: str
    interval: TauBounds | None
    relative_width: float | None


def assess_calibration(capture, *, max_relative_width=0.05):
    if not math.isfinite(max_relative_width) or not 0 < max_relative_width <= 1:
        raise ValueError("Precision policy must be in (0,1]")
    try:
        interval = timed_tau_bounds(capture)
    except ValueError:
        return CalibrationGate("CALIBRATION_REJECTED", None, None)
    width = (interval.high-interval.low)/interval.midpoint
    status = "READY" if width <= max_relative_width else "TIMING_UNRESOLVED"
    return CalibrationGate(status, interval, width)


if __name__ == "__main__":
    from timecal_edge_timestamp_windows import generate_tagged
    print(f"CN.3: {assess_calibration(generate_tagged())}")
