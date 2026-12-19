"""BAI 342 - CR.2: COMPLETED ACQUISITION RECORD.

BUOC 1 - HOP CONG CU
  Store observed identity, monotonic start/completion times and timed pulse.
  The teaching pulse spans100ms. Completion must not precede start+100ms;
  final sample's earliest physical time must fit the elapsed host window.
  Voltage/timestamp validation reuses CO before component inference.
BUOC 2 - TU LAM
  A record claims completion50ms after start but contains samples through
  100ms. Why reject instead of trusting a good-looking fitted ESR?
BUOC 3 - PHONG VE
  Host and pulse elapsed times assumed comparable physical seconds under
  the declared timing model. Caller truthfully reports identity/times; a
  transient configuration change restored before completion is undetected.
  Completion may include transfer overhead. No attestation. CPU/RAM O(N).
BUOC 4 - KIEM CHUNG VA GIT
  Check finite time/order, short capture and malformed pulse bounds.
"""

from dataclasses import dataclass
import math
from evidence_edge_measurement_identity import MeasurementIdentity
from pulsetime_edge_tagged_capture import TimedPulse, pulse_windows


@dataclass(frozen=True)
class CompletedPulse:
    identity: MeasurementIdentity
    started_s: float
    completed_s: float
    capture: TimedPulse

    def __post_init__(self):
        if not isinstance(self.identity, MeasurementIdentity) or not isinstance(self.capture, TimedPulse):
            raise ValueError("Typed identity and timed pulse required")
        if not all(math.isfinite(v) for v in (self.started_s, self.completed_s)) or not 0 <= self.started_s <= self.completed_s <= 1e9:
            raise ValueError("Invalid monotonic completion times")


def validate_completion(record):
    windows = pulse_windows(record.capture)
    if record.completed_s < record.started_s+.1:
        raise ValueError("Record cannot contain the complete100ms teaching pulse")
    if record.started_s+windows[-1][0] > record.completed_s:
        raise ValueError("Last sample cannot fit within completion window")
    return windows


if __name__ == "__main__":
    from pulsetime_edge_tagged_capture import generate_timed
    record = CompletedPulse(MeasurementIdentity('sensor-A','filter-v1','boot-1'), 10.5, 10.6, generate_timed())
    print(f"CR.2: validated samples={len(validate_completion(record))}")
