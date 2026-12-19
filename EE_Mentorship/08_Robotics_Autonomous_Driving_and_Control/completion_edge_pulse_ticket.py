"""BAI 341 - CR.1: IMMUTABLE PULSE REQUEST SNAPSHOT.

BUOC 1 - HOP CONG CU
  Snapshot calibration, reference, identity and monotonic issue time.
    deadline=min(issue+latency_budget, calibration_expiry, reference_expiry)
  CQ must authorize a full100ms pulse at issue. Budget250ms by default
  includes queue/acquisition/analysis latency; no waiting or scheduler here.
BUOC 2 - TU LAM
  Issue11.8s, reference expires12s: is the deadline12.05s or12s? How much
  time remains for acquisition if it waits in a queue until11.95s?
BUOC 3 - PHONG VE
  Trusted frozen metadata, not a hardware lease or one-use capability.
  Repeated finalization is possible; no concurrency/duplicate suppression.
  Monotonic caller time and same clock domain required. CPU/RAM O(1).
BUOC 4 - KIEM CHUNG VA GIT
  Test expiry-limited deadline, bad budgets and stale issue rejection.
  Clock semantics: https://docs.python.org/3/library/time.html#time.monotonic
"""

from dataclasses import dataclass
import math
from evidence_edge_measurement_identity import BoundCalibration, MeasurementIdentity
from evidence_edge_reference_freshness import ReferenceEvidence
from evidence_edge_acquisition_gate import authorize


@dataclass(frozen=True)
class PulseTicket:
    calibration: BoundCalibration
    reference: ReferenceEvidence
    identity: MeasurementIdentity
    issued_s: float
    latency_budget_s: float = 0.25

    def __post_init__(self):
        if not all(math.isfinite(v) for v in (self.issued_s, self.latency_budget_s)) or not 0 <= self.issued_s <= 1e9 or not .1 <= self.latency_budget_s <= 1:
            raise ValueError("Finite issue time0..1e9s and latency budget0.1..1s required")
        gate = authorize(self.calibration, self.reference, self.identity, self.issued_s)
        if gate.status != "READY":
            raise ValueError(gate.status)

    @property
    def deadline_s(self):
        session = self.calibration.session
        return min(self.issued_s+self.latency_budget_s,
                   session.acquired_s+session.lifetime_s,
                   self.reference.completed_s+self.reference.lifetime_s)


if __name__ == "__main__":
    from evidence_edge_bound_health_capstone import evidence_fixtures
    calibration, reference = evidence_fixtures()
    ticket = PulseTicket(calibration, reference, calibration.identity, 10.5)
    print(f"CR.1: deadline={ticket.deadline_s} s")
