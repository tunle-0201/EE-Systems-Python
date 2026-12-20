"""BAI 348 - CS.4: CANCELLED & DUPLICATE COMPLETION CAPSTONE.

BUOC 1 - HOP CONG CU
  CS bounded registry/state owner wraps CR result gate. Healthy/high-ESR/
  boundary publish once; duplicate finish and cancellation before or after
  logical start publish no bounds. Late finish is consumed as CR rejection.
BUOC 2 - TU LAM
  Trace every state change. Add finish after a deadline rejection and show
  why the request cannot be retried with an earlier fabricated timestamp.
BUOC 3 - PHONG VE
  Offline event-order simulation; cancel does not stop a real pulse. Owner
  lifetime and handles are local to one process. No threaded race proof,
  durable delivery guarantee or hardware attestation. RAM O(capacity).
BUOC 4 - KIEM CHUNG VA GIT
  Check decisions, terminal states and no duplicate inference; commit/push.
"""

from lifecycle_edge_completion_owner import CompletionOwner
from completion_edge_health_capstone import fixtures


def run():
    owner = CompletionOwner(capacity=6)
    results = []
    for esr in (.5, 1.04, 1):
        ticket, record = fixtures(esr)
        handle = owner.issue(ticket)
        owner.start(handle)
        results.append(owner.finish(handle,record,10.62))
        if esr == .5:
            results.append(owner.finish(handle,record,10.62))
    ticket, record = fixtures()
    for start_first in (False, True):
        handle = owner.issue(ticket)
        if start_first:
            owner.start(handle)
        owner.cancel(handle)
        results.append(owner.finish(handle,record,10.62))
    handle = owner.issue(ticket)
    owner.start(handle)
    results.append(owner.finish(handle,record,10.76))
    results.append(owner.finish(handle,record,10.62))
    return tuple(results)


if __name__ == '__main__':
    results = run()
    assert [r.status for r in results] == ['PASS','REQUEST_REJECTED','FAIL','UNCERTAIN',
        'REQUEST_REJECTED','REQUEST_REJECTED','DEADLINE_REJECTED','REQUEST_REJECTED']
    for result in results:
        print(f"CS.4: {result}")
