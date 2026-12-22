"""BAI 354 - CU.2: ADMIT AT ACTUAL DEQUEUE TIME.

BUOC 1 - HOP CONG CU
  Queue wait consumes ticket lifetime. Before logical start require:
    valid generation; state=PENDING; issue<=now; now+0.1<=deadline
  Then rerun CQ authorization at now for current evidence/drift validity.
  Read-only decision; owner state is not mutated by this function.
BUOC 2 - TU LAM
  Ticket issued10.5s/deadline10.75s: can100ms acquisition start10.65s?
  At10.7s? Why is checking now<=deadline insufficient?
BUOC 3 - PHONG VE
  Caller supplies truthful monotonic time. Admission is not an acquisition
  command or real-time guarantee; completion still needs CR gate. Queue
  entries may refer to retired generations and must be checked. CPU/RAM O(1).
BUOC 4 - KIEM CHUNG VA GIT
  Test inclusive latest-start boundary, stale generation and invalid times.
"""

import math
from evidence_edge_acquisition_gate import authorize


def can_start(owner, handle, now_s):
    try:
        ticket = owner.ticket(handle)
        state = owner.state(handle)
    except ValueError:
        return 'QUEUE_ENTRY_REJECTED'
    if state != 'PENDING':
        return 'QUEUE_ENTRY_REJECTED'
    if not math.isfinite(now_s) or now_s < ticket.issued_s or now_s+.1 > ticket.deadline_s:
        return 'START_DEADLINE_REJECTED'
    return authorize(ticket.calibration,ticket.reference,ticket.identity,now_s).status


if __name__ == '__main__':
    from recycle_edge_terminal_reclamation import ReusableOwner
    from completion_edge_health_capstone import fixtures
    owner = ReusableOwner(1)
    handle = owner.issue(fixtures()[0])
    print(f"CU.2: admission={can_start(owner,handle,10.7)}")
