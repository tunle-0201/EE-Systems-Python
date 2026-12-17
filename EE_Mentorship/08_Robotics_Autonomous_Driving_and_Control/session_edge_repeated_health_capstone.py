"""BAI 336 - CP.7: SESSION CHECKS & REPEATED HEALTH CAPSTONE.

BUOC 1 - HOP CONG CU
  Gate session/reference before each callback acquisition. Use CP.4 timed
  pulse bounds with distinct noise seeds, then CP.5/6 interval consensus
  and finite stopping. Same C/R/tau, same session clock/error assumptions.
BUOC 2 - TU LAM
  Predict run counts for healthy, high-ESR and boundary components. Add a
  changed component on run2; which assumption of intersection is broken?
BUOC 3 - PHONG VE
  Simulated starts10,10.2,10.4,10.6s recheck lifetime each run, tau held
  constant during this batch. Real callers must supply a fresh monotonic
  time each run. Shared systematics persist across seeds; no sqrt(N) gain.
  Bounded at4 acquisitions, offline only; no hardware certification.
BUOC 4 - KIEM CHUNG VA GIT
  Assert decisions and budget, update curriculum, test and push7 commits.
"""

from session_edge_health_capstone import evaluate, fixtures
from session_edge_bounded_repetition import repeat_health


def run():
    session, reference = fixtures()
    results = []
    for esr in (0.5, 1.04, 1.0):
        def acquire(index):
            result = evaluate(session, reference, 10+0.2*(index-1), esr=esr, seed=336+index)
            if result.bounds is None:
                raise ValueError(result.status)
            return result.bounds
        results.append(repeat_health(acquire))
    return tuple(results)


if __name__ == "__main__":
    results = run()
    assert [(r.status, r.runs) for r in results] == [("PASS", 2), ("FAIL", 2), ("UNCERTAIN", 4)]
    for result in results:
        print(f"CP.7: {result}")
