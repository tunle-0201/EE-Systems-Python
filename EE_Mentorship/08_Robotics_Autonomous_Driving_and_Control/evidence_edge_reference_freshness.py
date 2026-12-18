"""BAI 338 - CQ.2: TIMESTAMPED REFERENCE EVIDENCE.

BUOC 1 - HOP CONG CU
  Reference records identity, physical tau interval, acquisition completion
  time and allowed lifetime, in the identity's monotonic clock domain.
    age=now-reference_completion
    require now>=completion and now+duration<=completion+lifetime
  Check freshness through the ENTIRE requested pulse, not just its start.
BUOC 2 - TU LAM
  Reference completed10s, lifetime2s. Can a0.1s pulse start11.9s?11.95s?
BUOC 3 - PHONG VE
  Lifetime2s is exercise policy, not a NIST/device requirement. Caller must
  attach true completion time and correct identity. No authenticated clock,
  replay nonce or hardware attestation. Store only validated tau endpoints;
  no claim that sample count itself proves calibration. CPU/RAM O(1).
BUOC 4 - KIEM CHUNG VA GIT
  Test full horizon, future evidence, metadata and interval guards.
"""

from dataclasses import dataclass
import math
from afe_edge_settled_ramp_compensation import validate_tau
from cal_edge_tau_feasibility_bounds import TauBounds
from evidence_edge_measurement_identity import MeasurementIdentity


@dataclass(frozen=True)
class ReferenceEvidence:
    identity: MeasurementIdentity
    interval: TauBounds
    completed_s: float
    lifetime_s: float = 2.0

    def __post_init__(self):
        if not isinstance(self.identity, MeasurementIdentity) or not isinstance(self.interval, TauBounds):
            raise ValueError("Typed reference identity and tau interval required")
        validate_tau(self.interval.low, self.interval.low, self.interval.high)
        if not all(math.isfinite(v) for v in (self.completed_s, self.lifetime_s)) or self.completed_s < 0 or not 0 < self.lifetime_s <= 60:
            raise ValueError("Invalid reference completion/lifetime")


def reference_age(evidence, now_s, duration_s=0.1):
    if not all(math.isfinite(v) for v in (now_s, duration_s)) or not 0 <= duration_s <= 1:
        raise ValueError("Finite now and duration0..1s required")
    if now_s < evidence.completed_s or now_s+duration_s > evidence.completed_s+evidence.lifetime_s:
        raise ValueError("Reference is future-dated or stale for requested horizon")
    return now_s-evidence.completed_s


if __name__ == "__main__":
    evidence = ReferenceEvidence(MeasurementIdentity('sensor-A','filter-v1','boot-1'), TauBounds(.003,.00304,15), 10)
    print(f"CQ.2: reference age={reference_age(evidence,10.5)} s")
