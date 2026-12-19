"""BAI 344 - CR.4: ISSUE, ACQUIRE, COMPLETE, THEN PUBLISH.

BUOC 1 - HOP CONG CU
  CQ-valid immutable request -> synthetic pulse -> completion record -> CR
  result gate. Distinguish COMPONENT FAIL from unusable acquisition result.
  Cases: healthy, ESR1.04, ESR1.0, queued late, changed config, short capture,
  and analysis completed after deadline despite on-time acquisition.
BUOC 2 - TU LAM
  Predict which cases publish bounds; which failures happen only AFTER a
  pulse was acquired? Explain why an old PASS must not be used as fallback.
BUOC 3 - PHONG VE
  No real current source, timeout cancellation or single-use enforcement.
  Caller supplies truthful monotonic times and final config identity.
  Same one-pole/constant-current/stable-pulse assumptions as CO. O(samples).
BUOC 4 - KIEM CHUNG VA GIT
  Check seven outcomes, deadline boundaries, docs and four commits.
"""

from dataclasses import replace
from completion_edge_pulse_ticket import PulseTicket
from completion_edge_capture_record import CompletedPulse
from completion_edge_result_gate import finalize
from evidence_edge_bound_health_capstone import evidence_fixtures
from pulsetime_edge_tagged_capture import generate_timed


def fixtures(esr=.5):
    calibration, reference = evidence_fixtures()
    ticket = PulseTicket(calibration, reference, calibration.identity, 10.5)
    record = CompletedPulse(ticket.identity, 10.5, 10.6, generate_timed(esr=esr, tau=.00303, seed=344))
    return ticket, record


def run():
    ticket, record = fixtures()
    results = [finalize(*fixtures(esr), 10.62) for esr in (.5, 1.04, 1)]
    late = replace(record, started_s=10.7, completed_s=10.8)
    changed = replace(record, identity=replace(record.identity, config_revision='filter-v2'))
    short = replace(record, completed_s=10.55)
    results.extend((finalize(ticket,late,10.82), finalize(ticket,changed,10.62),
                    finalize(ticket,short,10.62), finalize(ticket,record,10.76)))
    return tuple(results)


if __name__ == "__main__":
    results = run()
    assert [r.status for r in results] == ['PASS','FAIL','UNCERTAIN','DEADLINE_REJECTED',
                                           'IDENTITY_REJECTED','CAPTURE_REJECTED','DEADLINE_REJECTED']
    for result in results:
        print(f"CR.4: {result}")
