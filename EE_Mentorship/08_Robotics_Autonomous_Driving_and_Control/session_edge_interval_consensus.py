"""BAI 334 - CP.5: INTERSECT REPEATED COMPONENT BOUNDS.

BUOC 1 - HOP CONG CU
  For SAME constant component measured repeatedly with valid hard bounds:
    C_low=max(C_low_i); C_high=min(C_high_i), likewise R.
  Empty intersection -> measurement/model inconsistency. Correlated errors
  need no independence assumption when every interval contains same truth.
BUOC 2 - TU LAM
  Intersect C[39,41]/[40,42]mF and R[.48,.52]/[.49,.53]ohm. Then make
  one interval disjoint. Why is averaging the two intervals unjustified?
BUOC 3 - PHONG VE
  Constant C/R and compatible conditions REQUIRED. Shared systematic error
  is not reduced by repetition; identical intervals give identical result.
  Intersection of outer boxes does not prove a jointly feasible plant.
  Two intervals only per operation: CPU/RAM O(1); no confidence claim.
BUOC 4 - KIEM CHUNG VA GIT
  Test truth preservation, idempotence and contradictory data rejection.
"""

from pulse_edge_bounded_health_gate import HealthBounds, classify


def intersect_health(left, right):
    classify(left)
    classify(right)
    result = HealthBounds(max(left.c_low, right.c_low), min(left.c_high, right.c_high),
                          max(left.r_low, right.r_low), min(left.r_high, right.r_high))
    classify(result)  # Also rejects an empty intersection.
    return result


if __name__ == "__main__":
    print(f"CP.5: {intersect_health(HealthBounds(.039,.041,.48,.52), HealthBounds(.040,.042,.49,.53))}")
