"""BAI 332 - CP.3: REFERENCE COMPATIBILITY CHECK.

BUOC 1 - HOP CONG CU
  Compare an independently acquired reference tau interval [rlo,rhi] with
  age-expanded session [lo,hi]. Disjoint intervals contradict assumptions:
    compatible iff max(lo,rlo)<=min(hi,rhi)
  Use original expanded envelope downstream; overlap does not prove drift
  absent or justify shrinking the drift budget based on a point estimate.
BUOC 2 - TU LAM
  Compare reference[3.01,3.03]ms and[4.0,4.1]ms with CP.2 envelope.
BUOC 3 - PHONG VE
  Requires valid reference error bounds and same sensor configuration.
  Nonempty overlap is only a necessary consistency check. Expired session
  raises; caller must block measurement. CPU/RAM O(1), no hardware proof.
BUOC 4 - KIEM CHUNG VA GIT
  Test touching intervals, disjoint rejection and no silent narrowing.
"""

from dataclasses import dataclass
from afe_edge_settled_ramp_compensation import validate_tau
from cal_edge_tau_feasibility_bounds import TauBounds
from session_edge_drift_envelope import drift_envelope


@dataclass(frozen=True)
class ReferenceCheck:
    status: str
    envelope: TauBounds


def check_reference(session, reference, now_s, *, rate=5e-6):
    validate_tau(reference.low, reference.low, reference.high)
    envelope = drift_envelope(session, now_s, rate=rate)
    compatible = max(envelope.low, reference.low) <= min(envelope.high, reference.high)
    return ReferenceCheck("COMPATIBLE" if compatible else "REFERENCE_REJECTED", envelope)


if __name__ == "__main__":
    from session_edge_calibration_lifetime import CalibrationSession
    print(f"CP.3: {check_reference(CalibrationSession(0.00298, 0.00304, 0), TauBounds(0.003, 0.00302, 15), 10)}")
