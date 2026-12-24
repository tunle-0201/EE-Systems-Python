"""BAI 362 - CW.2: FINAL READ-ONLY START CONFIRMATION.

BUOC 1 - HOP CONG CU
  CU dequeue moves request to logical RUNNING. Before physical acquisition,
  resolve exact running generation again and check a NEW clock reading:
    issue<=now; now+0.1<=deadline; CQ authorization at now
  Return READY only if complete100ms pulse still fits the evidence horizon.
BUOC 2 - TU LAM
  Compare confirmations10.65s and10.650001s for deadline10.75s. Which one
  is allowed? Does READY prove the hardware command executes instantly?
BUOC 3 - PHONG VE
  Read-only check, not a hardware command; adapter must bound any delay
  AFTER confirmation or check again at actual start. CR completion checks
  remain mandatory. Same trusted metadata/model assumptions as CU. O(1).
BUOC 4 - KIEM CHUNG VA GIT
  Verify RUNNING-only, generation, latest-start boundary and no mutation.
"""

import math
from evidence_edge_acquisition_gate import authorize


def confirm_start(dispatcher, handle, now_s):
    try:
        ticket = dispatcher.running_ticket(handle)
    except ValueError:
        return 'REQUEST_REJECTED'
    if not math.isfinite(now_s) or now_s < ticket.issued_s or now_s+.1 > ticket.deadline_s:
        return 'CONFIRM_DEADLINE_REJECTED'
    return authorize(ticket.calibration,ticket.reference,ticket.identity,now_s).status


if __name__ == '__main__':
    from dispatch_edge_bounded_dispatcher import BoundedDispatcher
    from completion_edge_health_capstone import fixtures
    dispatcher = BoundedDispatcher(1,1)
    handle = dispatcher.submit(fixtures()[0])
    dispatcher.start_next(10.52)
    print(f"CW.2: {confirm_start(dispatcher,handle,10.7)}")
