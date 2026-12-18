"""BAI 337 - CQ.1: BIND CALIBRATION TO A MEASUREMENT IDENTITY.

BUOC 1 - HOP CONG CU
  Identity=(sensor_id, config_revision, clock_domain). All three must match
  exactly between calibration, reference and requested pulse. Config revision
  must change when gain/range/filter/firmware measurement behavior changes;
  clock domain must change after timer reset/reboot. Names are caller-owned.
BUOC 2 - TU LAM
  Two sensors both have tau3ms. May sensor-A calibration authorize sensor-B?
  What happens if the same sensor switches filter bandwidth or reboots?
BUOC 3 - PHONG VE
  Immutable metadata prevents accidental reassignment through normal code.
  It does not authenticate hardware, detect forged labels or establish SI
  traceability. Validate nonempty ASCII labels1..64 chars. CPU/RAM O(1).
BUOC 4 - KIEM CHUNG VA GIT
  Test equality, configuration/clock mismatch and malformed metadata.
  Context: https://www.nist.gov/metrology/metrological-traceability
"""

from dataclasses import dataclass
import re
from session_edge_calibration_lifetime import CalibrationSession


@dataclass(frozen=True)
class MeasurementIdentity:
    sensor_id: str
    config_revision: str
    clock_domain: str

    def __post_init__(self):
        for label in (self.sensor_id, self.config_revision, self.clock_domain):
            if not isinstance(label, str) or re.fullmatch(r"[A-Za-z0-9_.:-]{1,64}", label) is None:
                raise ValueError("Identity labels must contain1..64 ASCII token characters")


@dataclass(frozen=True)
class BoundCalibration:
    identity: MeasurementIdentity
    session: CalibrationSession

    def __post_init__(self):
        if not isinstance(self.identity, MeasurementIdentity) or not isinstance(self.session, CalibrationSession):
            raise ValueError("Typed identity and calibration session required")


if __name__ == "__main__":
    print(f"CQ.1: {BoundCalibration(MeasurementIdentity('sensor-A','filter-v1','boot-1'), CalibrationSession(.00298,.00304,0))}")
