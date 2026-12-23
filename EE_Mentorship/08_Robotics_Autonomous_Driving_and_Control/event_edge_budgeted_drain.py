"""BAI 358 - CV.2: FINITE PENDING-QUEUE DRAIN.

BUOC 1 - HOP CONG CU
  Consume at most budget1..16 CU entries, skipping stale/expired entries.
  Stop on READY (one logical acquisition), EMPTY, or BUDGET_EXHAUSTED.
  Report consumed and rejected counts. Remaining FIFO entries keep order.
BUOC 2 - TU LAM
  Queue=[stale,stale,ready], budget1. Predict two successive drain calls
  with budgets1 and2. How does this avoid an unbounded cleanup loop?
BUOC 3 - PHONG VE
  Count budget bounds work, not wall-clock latency. One supplied now is
  used throughout this pure simulation call; physical adapters must resample
  time or account for processing delay before hardware start. Single owner,
  CPU O(budget), RAM O(1); underlying queue/slots remain bounded by CU.
BUOC 4 - KIEM CHUNG VA GIT
  Test exact budgets, cancellation cleanup, FIFO preservation and empty input.
"""

from dataclasses import dataclass
import math
from recycle_edge_generation_pool import GenerationHandle


def validate_budget(budget):
    if type(budget) is not int or not 1 <= budget <= 16:
        raise ValueError("Drain budget must be integer1..16")


@dataclass(frozen=True)
class DrainResult:
    handle: GenerationHandle | None
    status: str
    consumed: int
    rejected: int


def drain_ready(dispatcher, now_s, *, budget=4):
    validate_budget(budget)
    if not math.isfinite(now_s) or not 0 <= now_s <= 1e9:
        raise ValueError("Finite drain time0..1e9s required")
    rejected = 0
    for consumed in range(budget):
        if not dispatcher.queued:
            return DrainResult(None,'EMPTY',consumed,rejected)
        result = dispatcher.start_next(now_s)
        if result.status == 'READY':
            return DrainResult(result.handle,'READY',consumed+1,rejected)
        rejected += 1
    status = 'BUDGET_EXHAUSTED' if dispatcher.queued else 'EMPTY'
    return DrainResult(None,status,budget,rejected)


if __name__ == '__main__':
    from dispatch_edge_bounded_dispatcher import BoundedDispatcher
    print(f"CV.2: {drain_ready(BoundedDispatcher(),10.5)}")
