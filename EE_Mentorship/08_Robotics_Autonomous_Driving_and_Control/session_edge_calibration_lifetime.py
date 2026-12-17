"""BAI 330 - CP.1: CALIBRATION SESSION LIFETIME.

BUOC 1 - HOP CONG CU
  Session stores physical tau interval, acquisition time and lifetime.
    age=now-acquired; end_age=age+measurement_duration
  Require age>=0 and end_age<=lifetime; equality at expiry is accepted.
  All times use ONE caller-owned monotonic seconds domain, not wall time.
BUOC 2 - TU LAM
  With acquired10s/lifetime60s, may a0.1s pulse start at69.95s? At69.9s?
BUOC 3 - PHONG VE
  Lifetime60s is a teaching policy, not a calibration standard. A valid age
  does not establish accuracy. Reject clock reversal, NaN and invalid tau.
  CPU/RAM O(1); no scheduling, hardware stimulus or persistent certificate.
BUOC 4 - KIEM CHUNG VA GIT
  Test inclusive expiry, full measurement duration and invalid metadata.
  Context: https://www.nist.gov/calibrations/recommended-calibration-interval
"""

from dataclasses import dataclass
import math
from afe_edge_settled_ramp_compensation import validate_tau


@dataclass(frozen=True)
class CalibrationSession:
    tau_low: float
    tau_high: float
    acquired_s: float
    lifetime_s: float = 60.0

    def __post_init__(self):
        validate_tau(self.tau_low, self.tau_low, self.tau_high)
        if not all(math.isfinite(v) for v in (self.acquired_s, self.lifetime_s)) or self.acquired_s < 0 or not 0 < self.lifetime_s <= 86400:
            raise ValueError("Invalid calibration session times")


def age_at(session, now_s, duration_s=0.1):
    if not all(math.isfinite(v) for v in (now_s, duration_s)) or not 0 <= duration_s <= 1:
        raise ValueError("Need finite time and duration0..1s")
    age = now_s-session.acquired_s
    if age < 0 or now_s+duration_s > session.acquired_s+session.lifetime_s:
        raise ValueError("Calibration expired or monotonic clock reversed")
    return age


if __name__ == "__main__":
    print(f"CP.1: age={age_at(CalibrationSession(0.00298, 0.00304, 0), 10)} s")
