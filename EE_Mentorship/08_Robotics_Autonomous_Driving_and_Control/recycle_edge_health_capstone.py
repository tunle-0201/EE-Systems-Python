"""BAI 352 - CT.4: RECYCLED REQUEST SLOT HEALTH CAPSTONE.

BUOC 1 - HOP CONG CU
  One slot reused for three requests, generations1/2/3. Each normal completion
  goes through CT/CR bounds. Deliver duplicate and old-generation completions
  between runs; reject without disturbing the new request. Limit3 forces
  permanent exhaustion after retiring the third generation, never wraps.
BUOC 2 - TU LAM
  Predict slot/generation/state after each issue/start/finish/retire. Why
  does safe counter exhaustion trade availability for avoiding stale alias?
BUOC 3 - PHONG VE
  Synthetic same-time fixtures isolate slot lifecycle behavior; real adapters
  need fresh tickets and monotonic timestamps. No hardware IO, persistence,
  thread synchronization or authentication. One slot RAM remains bounded.
BUOC 4 - KIEM CHUNG VA GIT
  Verify health decisions, stale rejection, exhaustion, docs and four commits.
"""

from dataclasses import dataclass
from completion_edge_result_gate import CompletedHealth
from completion_edge_health_capstone import fixtures
from recycle_edge_terminal_reclamation import ReusableOwner
from recycle_edge_generation_completion import finish_generation


@dataclass(frozen=True)
class ReuseDemo:
    results: tuple[CompletedHealth, ...]
    generations: tuple[int, ...]
    exhausted: bool


def run():
    owner = ReusableOwner(1, generation_limit=3)
    results, generations = [], []
    old = None
    for esr in (.5, 1.04, 1):
        ticket, record = fixtures(esr)
        handle = owner.issue(ticket)
        generations.append(handle.generation)
        owner.start(handle)
        if old is not None:
            results.append(finish_generation(owner,old,record,10.62))
        results.append(finish_generation(owner,handle,record,10.62))
        results.append(finish_generation(owner,handle,record,10.62))
        owner.retire(handle)
        old = handle
    try:
        owner.issue(fixtures()[0])
    except ValueError:
        exhausted = True
    else:
        exhausted = False
    return ReuseDemo(tuple(results), tuple(generations), exhausted)


if __name__ == '__main__':
    demo = run()
    assert demo.generations == (1,2,3) and demo.exhausted
    assert [r.status for r in demo.results] == ['PASS','REQUEST_REJECTED','REQUEST_REJECTED',
        'FAIL','REQUEST_REJECTED','REQUEST_REJECTED','UNCERTAIN','REQUEST_REJECTED']
    print(f"CT.4: {demo}")
