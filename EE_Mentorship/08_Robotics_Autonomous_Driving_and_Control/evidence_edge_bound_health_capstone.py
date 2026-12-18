"""BAI 340 - CQ.4: BOUND EVIDENCE BEFORE COMPONENT MEASUREMENT.

BUOC 1 - HOP CONG CU
  CQ identity/freshness/history gate -> CO timed pulse -> CK health bounds.
  Independent synthetic initial calibration and reference step acquisitions
  retain identity/time metadata. Reject before generating any pulse dataset.
BUOC 2 - TU LAM
  Predict good/high-ESR/boundary decisions, then reuse reference after reboot,
  configuration change, wrong sensor, expiry or impossible acquisition order.
BUOC 3 - PHONG VE
  Synthetic identifiers are trusted labels, not hardware attestation or SI
  traceability. Same pulse/model/voltage/current assumptions as CO/CP apply.
  No physical writes. Completion times supplied by test harness; reference
  tau treated as stable over its short acquisition. CPU/RAM O(samples).
BUOC 4 - KIEM CHUNG VA GIT
  Verify hardware-independent rejection paths, truth bounds, docs and push.
  Context: https://www.nist.gov/metrology/metrological-traceability
"""

from dataclasses import dataclass, replace
from evidence_edge_measurement_identity import MeasurementIdentity, BoundCalibration
from evidence_edge_reference_freshness import ReferenceEvidence
from evidence_edge_acquisition_gate import authorize
from session_edge_health_capstone import fixtures
from pulsetime_edge_tagged_capture import generate_timed
from pulsetime_edge_health_bounds import timed_health_bounds
from pulse_edge_bounded_health_gate import HealthBounds, classify


@dataclass(frozen=True)
class BoundHealth:
    name: str
    bounds: HealthBounds | None
    status: str


def evidence_fixtures():
    session, interval = fixtures()
    identity = MeasurementIdentity('sensor-A', 'filter-v1', 'boot-1')
    return BoundCalibration(identity, session), ReferenceEvidence(identity, interval, 10)


def evaluate(name, calibration, reference, requested_identity, now_s, *, esr=0.5):
    gate = authorize(calibration, reference, requested_identity, now_s)
    if gate.status != "READY":
        return BoundHealth(name, None, gate.status)
    pulse = generate_timed(esr=esr, tau=0.00303, seed=340)
    bounds = timed_health_bounds(pulse, tau_low=gate.envelope.low, tau_high=gate.envelope.high)
    return BoundHealth(name, bounds, classify(bounds))


def run():
    calibration, reference = evidence_fixtures()
    identity = calibration.identity
    cases = [("healthy", identity, reference, 10.5, .5),
             ("high-ESR", identity, reference, 10.5, 1.04),
             ("boundary", identity, reference, 10.5, 1.0),
             ("stale", identity, reference, 12, .5),
             ("wrong-sensor", replace(identity, sensor_id='sensor-B'), reference, 10.5, .5),
             ("changed-config", replace(identity, config_revision='filter-v2'), reference, 10.5, .5),
             ("rebooted-clock", replace(identity, clock_domain='boot-2'), reference, 10.5, .5),
             ("future-reference", identity, reference, 9, .5)]
    return tuple(evaluate(name, calibration, ref, requested, now, esr=esr)
                 for name, requested, ref, now, esr in cases)


if __name__ == "__main__":
    for result in run():
        print(f"CQ.4: {result}")
