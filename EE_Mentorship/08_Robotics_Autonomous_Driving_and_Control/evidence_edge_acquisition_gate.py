"""BAI 339 - CQ.3: AUTHORIZE A PULSE FROM MATCHED EVIDENCE.

BUOC 1 - HOP CONG CU
  Ordered checks: identity equality -> calibration-before-reference ordering
  -> reference freshness -> current session lifetime -> reference consistency
  at its COMPLETION TIME -> drift envelope at requested pulse time.
  Do not compare an old reference to only today's wider drift envelope:
  that could hide an inconsistency already present when reference was taken.
BUOC 2 - TU LAM
  A reference completed1s has tau3.12ms; initial interval[2.98,3.04]ms.
  At rate5us/s, could comparing only at20s mask incompatible earlier data?
BUOC 3 - PHONG VE
  READY returns the age-expanded pulse envelope, not the intersection with
  old reference bounds. No cryptographic authorization or physical accuracy
  claim. Configuration and clock-domain labels are trusted caller input.
  Tau constant within a pulse, declared drift between acquisitions. O(1).
BUOC 4 - KIEM CHUNG VA GIT
  Test rejection order, historical consistency and no silent narrowing.
"""

from dataclasses import dataclass
from cal_edge_tau_feasibility_bounds import TauBounds
from evidence_edge_reference_freshness import reference_age
from session_edge_calibration_lifetime import age_at
from session_edge_reference_check import check_reference
from session_edge_drift_envelope import drift_envelope


@dataclass(frozen=True)
class AcquisitionGate:
    status: str
    envelope: TauBounds | None


def authorize(calibration, reference, requested_identity, now_s):
    if not calibration.identity == reference.identity == requested_identity:
        return AcquisitionGate("IDENTITY_REJECTED", None)
    session = calibration.session
    if reference.completed_s < session.acquired_s:
        return AcquisitionGate("REFERENCE_ORDER_REJECTED", None)
    try:
        reference_age(reference, now_s)
    except ValueError:
        return AcquisitionGate("REFERENCE_TIME_REJECTED", None)
    try:
        age_at(session, now_s)
        check = check_reference(session, reference.interval, reference.completed_s)
        envelope = drift_envelope(session, now_s)
    except ValueError:
        return AcquisitionGate("CALIBRATION_REJECTED", None)
    if check.status != "COMPATIBLE":
        return AcquisitionGate("REFERENCE_REJECTED", None)
    return AcquisitionGate("READY", envelope)


if __name__ == "__main__":
    from evidence_edge_measurement_identity import MeasurementIdentity, BoundCalibration
    from evidence_edge_reference_freshness import ReferenceEvidence
    from session_edge_calibration_lifetime import CalibrationSession
    identity = MeasurementIdentity('sensor-A','filter-v1','boot-1')
    calibration = BoundCalibration(identity, CalibrationSession(.00298,.00304,0))
    reference = ReferenceEvidence(identity, TauBounds(.003,.00304,15), 10)
    print(f"CQ.3: {authorize(calibration,reference,identity,10.5)}")
