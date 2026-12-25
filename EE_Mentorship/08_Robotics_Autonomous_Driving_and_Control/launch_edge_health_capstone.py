"""BAI 368 - CX.4: LATENCY-RESERVED COMPONENT HEALTH.

BUOC 1 - HOP CONG CU
  CU logical start -> CX reserve command20ms/processing10ms -> synthetic
  actual start10ms later ->100ms pulse -> check observed launch delays ->CR.
  Healthy/high-ESR/boundary decisions plus late-command, late-publication and
  no-headroom scenarios. No-headroom case generates no pulse dataset.
BUOC 2 - TU LAM
  Predict acquisition count and which rejected results already have data.
  Change command bound to zero; how must the observed start change?
BUOC 3 - PHONG VE
  Per-case independent same-time simulations isolate latency budget logic.
  Real adapters need measured hard latency bounds, fresh times/tickets and
  hardware abort behavior. No sleep or physical command here. O(samples).
BUOC 4 - KIEM CHUNG VA GIT
  Verify timing gates, truth decisions, documentation and four commits.
"""

from dispatch_edge_bounded_dispatcher import BoundedDispatcher
from completion_edge_health_capstone import fixtures
from completion_edge_capture_record import CompletedPulse
from pulsetime_edge_tagged_capture import generate_timed
from launch_edge_reserved_confirmation import reserve_launch
from launch_edge_actual_start_gate import complete_launch


def run():
    statuses = []
    for esr, mode in ((.5,'normal'),(1.04,'normal'),(1,'normal'),
                       (.5,'late-command'),(.5,'late-publication'),(.5,'no-headroom')):
        dispatcher = BoundedDispatcher(1,1)
        ticket = fixtures()[0]
        handle = dispatcher.submit(ticket)
        dispatcher.start_next(10.52)
        decision = reserve_launch(dispatcher,handle,10.64 if mode=='no-headroom' else 10.6)
        if decision.status != 'READY':
            dispatcher.cancel(handle)
            statuses.append(decision.status)
            continue
        permit = decision.permit
        start = permit.latest_start_s+.001 if mode=='late-command' else permit.confirmed_s+.01
        capture = generate_timed(esr=esr,tau=.00303,seed=368)
        record = CompletedPulse(ticket.identity,start,start+.1,capture)
        published = permit.latest_publish_s+.001 if mode=='late-publication' else record.completed_s+.005
        statuses.append(complete_launch(dispatcher,permit,record,published).status)
    return tuple(statuses)


if __name__ == '__main__':
    statuses = run()
    assert statuses == ('PASS','FAIL','UNCERTAIN','LAUNCH_BUDGET_REJECTED',
                         'LAUNCH_BUDGET_REJECTED','LAUNCH_HEADROOM_REJECTED')
    print(f"CX.4: {statuses}")
