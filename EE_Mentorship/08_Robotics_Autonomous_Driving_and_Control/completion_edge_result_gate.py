"""BAI 343 - CR.3: RECHECK BEFORE PUBLISHING COMPONENT HEALTH.

BUOC 1 - HOP CONG CU
  Completion identity must match request. Require start>=issue, now>=end,
  now<=ticket.deadline. Validate complete data; reauthorize CQ at ACTUAL
  pulse start so queued work cannot reuse an obsolete drift envelope.
  Only then compute CO bounds and classify. Blocked results have no bounds.
BUOC 2 - TU LAM
  Issue10.5s/start10.7s/end10.8s: why can issue-time authorization succeed
  while finalization fails the250ms latency policy?
BUOC 3 - PHONG VE
  Publication time comes from caller, not a wall clock read hidden inside
  pure code. Deadline250ms is exercise policy, not a real-time guarantee.
  Metadata cannot detect false timestamps/config labels. Pulse constant-tau
  and all CO error/prior assumptions still apply. CPU/RAM O(samples).
BUOC 4 - KIEM CHUNG VA GIT
  Verify rejected completions never invoke C/ESR inference.
"""

from dataclasses import dataclass
import math
from completion_edge_capture_record import validate_completion
from evidence_edge_acquisition_gate import authorize
from pulsetime_edge_health_bounds import timed_health_bounds
from pulse_edge_bounded_health_gate import HealthBounds, classify


@dataclass(frozen=True)
class CompletedHealth:
    bounds: HealthBounds | None
    status: str


def finalize(ticket, record, now_s):
    if record.identity != ticket.identity:
        return CompletedHealth(None, "IDENTITY_REJECTED")
    if not math.isfinite(now_s) or record.started_s < ticket.issued_s or now_s < record.completed_s or now_s > ticket.deadline_s:
        return CompletedHealth(None, "DEADLINE_REJECTED")
    try:
        validate_completion(record)
    except ValueError:
        return CompletedHealth(None, "CAPTURE_REJECTED")
    gate = authorize(ticket.calibration, ticket.reference, ticket.identity, record.started_s)
    if gate.status != "READY":
        return CompletedHealth(None, gate.status)
    try:
        bounds = timed_health_bounds(record.capture, tau_low=gate.envelope.low, tau_high=gate.envelope.high)
        status = classify(bounds)
    except ValueError:
        return CompletedHealth(None, "CAPTURE_REJECTED")
    return CompletedHealth(bounds, status)


if __name__ == "__main__":
    from completion_edge_pulse_ticket import PulseTicket
    from completion_edge_capture_record import CompletedPulse
    from evidence_edge_bound_health_capstone import evidence_fixtures
    from pulsetime_edge_tagged_capture import generate_timed
    calibration, reference = evidence_fixtures()
    ticket = PulseTicket(calibration, reference, calibration.identity, 10.5)
    record = CompletedPulse(ticket.identity, 10.5, 10.6, generate_timed(tau=.00303))
    print(f"CR.3: {finalize(ticket,record,10.62)}")
