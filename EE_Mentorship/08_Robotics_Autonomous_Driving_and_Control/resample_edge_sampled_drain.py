"""BAI 363 - CW.3: RESAMPLED DEQUEUE & CONFIRMATION LOOP.

BUOC 1 - HOP CONG CU
  For at most budget1..16 entries: sample clock, CU dequeue, and if READY
  sample AGAIN before CW confirmation. Failed confirmation cancels/retires
  logical RUNNING request without acquisition, then proceeds within budget.
  Report final status/counts/last rejection and confirmed start timestamp.
BUOC 2 - TU LAM
  Queue[readyA,readyB], clock[10.52,10.7,10.71]: predict cancellation and
  expiry outcomes. Why must a failed second clock read reclaim A's slot?
BUOC 3 - PHONG VE
  At most2*budget reads; count bound excludes arbitrary reader latency.
  Reader is nonmutating/single-owner. Clock errors after logical start
  cancel/reclaim then propagate; before dequeue leave queue unchanged.
  No physical IO or guarantee against delay after final confirmation.
BUOC 4 - KIEM CHUNG VA GIT
  Test processing-time expiry, fresh read per entry and exception cleanup.
"""

from dataclasses import dataclass
from recycle_edge_generation_pool import GenerationHandle
from event_edge_budgeted_drain import validate_budget
from resample_edge_start_confirmation import confirm_start


@dataclass(frozen=True)
class SampledDrain:
    handle: GenerationHandle | None
    status: str
    started_s: float | None
    consumed: int
    rejected: int
    last_rejection: str | None


def drain_sampled(dispatcher, clock, *, budget=4):
    validate_budget(budget)
    rejected, last = 0, None
    for consumed in range(budget):
        if not dispatcher.queued:
            return SampledDrain(None,'EMPTY',None,consumed,rejected,last)
        result = dispatcher.start_next(clock.sample())
        if result.status == 'READY':
            try:
                actual_start = clock.sample()
                status = confirm_start(dispatcher,result.handle,actual_start)
            except BaseException:
                dispatcher.cancel(result.handle)
                raise
            if status == 'READY':
                return SampledDrain(result.handle,'READY',actual_start,consumed+1,rejected,last)
            dispatcher.cancel(result.handle)
            last = status
        else:
            last = result.status
        rejected += 1
    status = 'BUDGET_EXHAUSTED' if dispatcher.queued else 'EMPTY'
    return SampledDrain(None,status,None,budget,rejected,last)


if __name__ == '__main__':
    from dispatch_edge_bounded_dispatcher import BoundedDispatcher
    from resample_edge_clock_reader import SampledClock
    from completion_edge_health_capstone import fixtures
    dispatcher = BoundedDispatcher(1,1)
    dispatcher.submit(fixtures()[0])
    readings = iter((10.52,10.7))
    print(f"CW.3: {drain_sampled(dispatcher,SampledClock(lambda:next(readings)))}")
