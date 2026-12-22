"""BAI 356 - CU.4: QUEUED HEALTH ACQUISITION CAPSTONE.

BUOC 1 - HOP CONG CU
  Submit CR tickets -> bounded FIFO -> actual-time admission -> synthetic
  pulse only for READY -> CT/CR completion -> terminal slot reclamation.
  Healthy/high-ESR/boundary decisions plus expired queue/cancelled entry/
  duplicate completion. Each rejected admission generates no pulse data.
BUOC 2 - TU LAM
  Predict decisions and acquisition count before running. Add a queue-full
  submission and check both pending order and next generation are unchanged.
BUOC 3 - PHONG VE
  Offline synthetic acquisition adapter, truthful labels/times assumed.
  Start time and100ms capture are fixed by harness after READY. No scheduling
  latency proof, hardware cancellation or multithread synchronization. RAM
  queue+slots bounded; CO physical/error assumptions still apply.
BUOC 4 - KIEM CHUNG VA GIT
  Verify decisions, no rejected acquisition, docs and four commits.
"""

from dispatch_edge_bounded_dispatcher import BoundedDispatcher
from completion_edge_pulse_ticket import PulseTicket
from completion_edge_capture_record import CompletedPulse
from evidence_edge_bound_health_capstone import evidence_fixtures
from pulsetime_edge_tagged_capture import generate_timed


def ticket_fixture():
    calibration, reference = evidence_fixtures()
    return PulseTicket(calibration,reference,calibration.identity,10.5)


def run():
    dispatcher = BoundedDispatcher(1,2)
    ticket = ticket_fixture()
    statuses = []
    first = None
    first_record = None
    for esr in (.5,1.04,1):
        handle = dispatcher.submit(ticket)
        start = dispatcher.start_next(10.52)
        assert start.status == 'READY' and start.handle == handle
        capture = generate_timed(esr=esr,tau=.00303,seed=356)
        record = CompletedPulse(ticket.identity,10.52,10.62,capture)
        statuses.append(dispatcher.complete(handle,record,10.64).status)
        if first is None:
            first, first_record = handle, record
    dispatcher.submit(ticket)
    statuses.append(dispatcher.start_next(10.7).status)
    cancelled = dispatcher.submit(ticket)
    dispatcher.cancel(cancelled)
    statuses.append(dispatcher.start_next(10.52).status)
    statuses.append(dispatcher.complete(first,first_record,10.64).status)
    return tuple(statuses)


if __name__ == '__main__':
    statuses = run()
    assert statuses == ('PASS','FAIL','UNCERTAIN','START_DEADLINE_REJECTED',
                         'QUEUE_ENTRY_REJECTED','REQUEST_REJECTED')
    print(f"CU.4: {statuses}")
