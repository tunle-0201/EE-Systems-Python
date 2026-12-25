"""BAI 367 - CX.3: VERIFY OBSERVED START AND RESULT DELAY.

BUOC 1 - HOP CONG CU
  For the permit's exact RUNNING handle require observed start in
  [confirmation,confirmation+command_bound]. Publication must be after
  completion and no later than BOTH permit.latest_publish and
  actual_start+100ms+processing_bound. Then CU/CR infer health and retire.
BUOC 2 - TU LAM
  A starts early but publication uses all reserved command slack. Why can
  it still violate the separately declared result-processing delay bound?
BUOC 3 - PHONG VE
  Rejecting an already captured result does not undo physical stimulus.
  Caller timestamps/labels and budget evidence are trusted. Bad timing
  cancels/retires without inference; unknown generations never affect new
  requests. CR remains mandatory for data/identity/deadline checks. O(N).
BUOC 4 - KIEM CHUNG VA GIT
  Test observed-delay violation, duplicate/stale permits and no inference.
"""

import math
from completion_edge_result_gate import CompletedHealth


def complete_launch(dispatcher, permit, record, published_s):
    try:
        dispatcher.running_ticket(permit.handle)
    except ValueError:
        return CompletedHealth(None,'REQUEST_REJECTED')
    if (not math.isfinite(published_s) or record.started_s < permit.confirmed_s
            or record.started_s > permit.latest_start_s or published_s < record.completed_s
            or published_s > permit.latest_publish_s
            or published_s > record.started_s+.1+permit.budget.processing_s):
        dispatcher.cancel(permit.handle)
        return CompletedHealth(None,'LAUNCH_BUDGET_REJECTED')
    return dispatcher.complete(permit.handle,record,published_s)


if __name__ == '__main__':
    from dataclasses import replace
    from dispatch_edge_bounded_dispatcher import BoundedDispatcher
    from completion_edge_health_capstone import fixtures
    from launch_edge_reserved_confirmation import reserve_launch
    ticket, record = fixtures()
    dispatcher = BoundedDispatcher(1,1)
    handle = dispatcher.submit(ticket)
    dispatcher.start_next(10.52)
    permit = reserve_launch(dispatcher,handle,10.6).permit
    late = replace(record,started_s=permit.latest_start_s+.001,completed_s=10.73)
    print(f"CX.3: {complete_launch(dispatcher,permit,late,10.73)}")
