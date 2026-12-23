"""BAI 360 - CV.4: CHRONOLOGICAL BUDGETED HEALTH DISPATCH.

BUOC 1 - HOP CONG CU
  Two cancelled entries precede healthy work. Drain budgets1 then2 clean
  stale queue without an unbounded loop. Fresh tickets and increasing event
  times then measure healthy/high-ESR/boundary components through CU/CR.
BUOC 2 - TU LAM
  Predict consumed/rejected counts and health outcomes. After final time
  11.04s, attempt a10.5s event; explain why it must not change any state.
BUOC 3 - PHONG VE
  Synthetic event times, one clock domain, stable tau3.03ms within pulses.
  Count budgets are not real-time guarantees. No physical IO, threaded
  synchronization or restart persistence; all CO/CQ bounds assumptions apply.
BUOC 4 - KIEM CHUNG VA GIT
  Verify budgets, chronological acquisition, blocked rollback and four commits.
"""

from dataclasses import dataclass
from event_edge_guarded_dispatcher import GuardedDispatcher
from completion_edge_pulse_ticket import PulseTicket
from completion_edge_capture_record import CompletedPulse
from evidence_edge_bound_health_capstone import evidence_fixtures
from pulsetime_edge_tagged_capture import generate_timed


@dataclass(frozen=True)
class TimelineDemo:
    statuses: tuple[str, ...]
    drain_counts: tuple[int, ...]
    rollback_rejected: bool


def run():
    dispatcher = GuardedDispatcher(1,3)
    calibration, reference = evidence_fixtures()
    initial = PulseTicket(calibration,reference,calibration.identity,10.5)
    for _ in range(2):
        old = dispatcher.submit(initial,10.5)
        dispatcher.cancel(old,10.5)
    statuses, counts = [], []
    for index, esr in enumerate((.5,1.04,1)):
        issued = 10.5+index*.2
        ticket = PulseTicket(calibration,reference,calibration.identity,issued)
        handle = dispatcher.submit(ticket,issued)
        if index == 0:
            first = dispatcher.next_ready(issued+.02,budget=1)
            assert first.status == 'BUDGET_EXHAUSTED'
            counts.append(first.consumed)
        start = dispatcher.next_ready(issued+.02,budget=2)
        assert start.status == 'READY' and start.handle == handle
        counts.append(start.consumed)
        capture = generate_timed(esr=esr,tau=.00303,seed=360+index)
        record = CompletedPulse(ticket.identity,issued+.02,issued+.02+.1,capture)
        statuses.append(dispatcher.complete(handle,record,issued+.14).status)
    try:
        dispatcher.next_ready(10.5)
    except ValueError:
        rollback_rejected = True
    else:
        rollback_rejected = False
    return TimelineDemo(tuple(statuses),tuple(counts),rollback_rejected)


if __name__ == '__main__':
    demo = run()
    assert demo.statuses == ('PASS','FAIL','UNCERTAIN')
    assert demo.drain_counts == (1,2,1,1) and demo.rollback_rejected
    print(f"CV.4: {demo}")
