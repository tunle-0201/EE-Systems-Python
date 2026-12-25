"""BAI 366 - CX.2: RESERVE HEADROOM BEFORE LAUNCH.

BUOC 1 - HOP CONG CU
  CW confirm at now -> require now+command+100ms+processing<=deadline.
  Recheck CQ at latest possible start now+command. Permit stores exact
  generation handle, confirmation time and immutable delay budget.
BUOC 2 - TU LAM
  Confirm10.62s with default budget/deadline10.75s: boundary acceptance?
  Compare a request that fits100ms but cannot fit command/processing delay.
BUOC 3 - PHONG VE
  Read-only decision; caller cancels on denial. A permit is trusted local
  metadata, not hardware attestation or proof latency bounds hold. CO still
  assumes constant tau within pulse. No physical IO. CPU/RAM O(1).
BUOC 4 - KIEM CHUNG VA GIT
  Verify headroom boundary, latest-start evidence check and no mutation.
"""

from dataclasses import dataclass
import math
from recycle_edge_generation_pool import GenerationHandle
from launch_edge_latency_budget import LaunchBudget
from resample_edge_start_confirmation import confirm_start
from evidence_edge_acquisition_gate import authorize


@dataclass(frozen=True)
class LaunchPermit:
    handle: GenerationHandle
    confirmed_s: float
    budget: LaunchBudget

    def __post_init__(self):
        if not isinstance(self.handle,GenerationHandle) or not isinstance(self.budget,LaunchBudget):
            raise ValueError("Typed generation handle and latency budget required")
        if not math.isfinite(self.confirmed_s) or not 0 <= self.confirmed_s <= 1e9:
            raise ValueError("Finite confirmation time0..1e9s required")

    @property
    def latest_start_s(self):
        return self.confirmed_s+self.budget.command_s

    @property
    def latest_publish_s(self):
        return self.confirmed_s+self.budget.reserved_s


@dataclass(frozen=True)
class LaunchDecision:
    permit: LaunchPermit | None
    status: str


def reserve_launch(dispatcher, handle, now_s, budget=LaunchBudget()):
    if not isinstance(budget,LaunchBudget):
        raise ValueError("Validated launch budget required")
    status = confirm_start(dispatcher,handle,now_s)
    if status != 'READY':
        return LaunchDecision(None,status)
    ticket = dispatcher.running_ticket(handle)
    if now_s+budget.reserved_s > ticket.deadline_s:
        return LaunchDecision(None,'LAUNCH_HEADROOM_REJECTED')
    gate = authorize(ticket.calibration,ticket.reference,ticket.identity,now_s+budget.command_s)
    if gate.status != 'READY':
        return LaunchDecision(None,gate.status)
    return LaunchDecision(LaunchPermit(handle,now_s,budget),'READY')


if __name__ == '__main__':
    from dispatch_edge_bounded_dispatcher import BoundedDispatcher
    from completion_edge_health_capstone import fixtures
    dispatcher = BoundedDispatcher(1,1)
    handle = dispatcher.submit(fixtures()[0])
    dispatcher.start_next(10.52)
    print(f"CX.2: {reserve_launch(dispatcher,handle,10.64).status}")
