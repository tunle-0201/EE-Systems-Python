"""BAI 335 - CP.6: FINITE REPEATED-MEASUREMENT POLICY.

BUOC 1 - HOP CONG CU
  Fold health intervals by intersection. After at least min_runs, stop on
  PASS/FAIL; otherwise consume at most max_runs, then report UNCERTAIN.
  Contradictory/invalid evidence -> MEASUREMENT_REJECTED, no majority vote.
BUOC 2 - TU LAM
  Feed one PASS, then a contradiction. Why require a preset minimum? Can
  more copies of a systematic-error interval turn UNCERTAIN into PASS?
BUOC 3 - PHONG VE
  This is a bounded stopping policy, not a statistical sequential test.
  One independent dataset per callback call; identity/physical stability
  must be enforced by caller. Budget2..16, min2..max. CPU O(max_runs),
  RAM O(1) excluding acquisition arrays. Acquisition exceptions propagate.
BUOC 4 - KIEM CHUNG VA GIT
  Verify minimum calls, exact maximum budget and contradiction handling.
"""

from dataclasses import dataclass
from pulse_edge_bounded_health_gate import HealthBounds, classify
from session_edge_interval_consensus import intersect_health


@dataclass(frozen=True)
class RepeatedHealth:
    bounds: HealthBounds | None
    status: str
    runs: int


def repeat_health(acquire, *, min_runs=2, max_runs=4):
    if type(min_runs) is not int or type(max_runs) is not int or not 2 <= min_runs <= max_runs <= 16:
        raise ValueError("Need integer2<=min_runs<=max_runs<=16")
    combined = None
    for run in range(1, max_runs+1):
        evidence = acquire(run)
        try:
            classify(evidence)
            combined = evidence if combined is None else intersect_health(combined, evidence)
        except ValueError:
            return RepeatedHealth(None, "MEASUREMENT_REJECTED", run)
        status = classify(combined)
        if run >= min_runs and status != "UNCERTAIN":
            return RepeatedHealth(combined, status, run)
    return RepeatedHealth(combined, "UNCERTAIN", max_runs)


if __name__ == "__main__":
    print(f"CP.6: {repeat_health(lambda run: HealthBounds(.039,.041,.48,.52))}")
