"""BAI 331 - CP.2: AGE-EXPANDED TAU ENVELOPE.

BUOC 1 - HOP CONG CU
  Independent engineering assumption |tau(t)-tau(0)|<=rate*t, rate in s/s.
    delta=rate*(age+duration); low=initial_low-delta; high=initial_high+delta
  Cover the entire requested measurement horizon; never divide by sqrt(N).
BUOC 2 - TU LAM
  Expand [2.98,3.04]ms at age10s, duration0.1s, rate5us/s. Compare age30s.
BUOC 3 - PHONG VE
  Rate is supplied evidence, NOT inferred from this simulation or a NIST
  recommendation. Envelope cannot model arbitrary jumps. Reject bounds
  outside physical teaching tau domain instead of clamping. CPU/RAM O(1).
BUOC 4 - KIEM CHUNG VA GIT
  Verify zero-rate identity, monotonic expansion, expiry and domain guards.
  Context: https://www.itl.nist.gov/div898/handbook/mpc/section4/mpc453.htm
"""

import math
from cal_edge_tau_feasibility_bounds import TauBounds
from afe_edge_settled_ramp_compensation import validate_tau
from session_edge_calibration_lifetime import age_at


def drift_envelope(session, now_s, *, rate=5e-6, duration_s=0.1):
    if not math.isfinite(rate) or not 0 <= rate <= 0.001:
        raise ValueError("Drift rate must be0..0.001 s/s")
    age = age_at(session, now_s, duration_s)
    delta = rate*(age+duration_s)
    low, high = session.tau_low-delta, session.tau_high+delta
    validate_tau(low, low, high)
    return TauBounds(low, high, 0)


if __name__ == "__main__":
    from session_edge_calibration_lifetime import CalibrationSession
    print(f"CP.2: {drift_envelope(CalibrationSession(0.00298, 0.00304, 0), 10)}")
