"""BAI 333 - CP.4: SESSION-GATED COMPONENT HEALTH.

BUOC 1 - HOP CONG CU
  CP.1 age guard -> CP.2 drift envelope -> CP.3 reference consistency ->
  CO timed pulse bounds -> CK health classifier. Expiry/reference failure
  produce no capacitor bounds and never command a pulse, even in simulation.
BUOC 2 - TU LAM
  Predict healthy, ESR1.04ohm, ESR1ohm, expired and disjoint-reference cases.
BUOC 3 - PHONG VE
  Constant tau WITHIN each short pulse remains CO assumption. Age envelope
  covers changes between acquisitions; this is not a time-varying filter
  solver. Reference and initial calibration independently acquired; stable
  configuration/current/voltage bounds still required. CPU/RAM O(samples).
BUOC 4 - KIEM CHUNG VA GIT
  Verify PASS/FAIL/UNCERTAIN/CALIBRATION_REJECTED/REFERENCE_REJECTED.
"""

from dataclasses import dataclass
from session_edge_calibration_lifetime import CalibrationSession
from session_edge_reference_check import check_reference
from timecal_edge_timestamp_windows import generate_tagged
from timecal_edge_tau_time_bounds import timed_tau_bounds
from pulsetime_edge_tagged_capture import generate_timed
from pulsetime_edge_health_bounds import timed_health_bounds
from pulse_edge_bounded_health_gate import HealthBounds, classify


@dataclass(frozen=True)
class SessionHealth:
    bounds: HealthBounds | None
    status: str


def evaluate(session, reference, now_s, *, capacitance=0.040, esr=0.5, tau=0.00303, seed=333):
    try:
        check = check_reference(session, reference, now_s)
    except ValueError:
        return SessionHealth(None, "CALIBRATION_REJECTED")
    if check.status != "COMPATIBLE":
        return SessionHealth(None, check.status)
    pulse = generate_timed(capacitance, esr, tau=tau, seed=seed)
    envelope = check.envelope
    bounds = timed_health_bounds(pulse, tau_low=envelope.low, tau_high=envelope.high)
    return SessionHealth(bounds, classify(bounds))


def fixtures():
    initial = timed_tau_bounds(generate_tagged(seed=330))
    session = CalibrationSession(initial.low, initial.high, 0)
    reference = timed_tau_bounds(generate_tagged(0.00303, seed=332))
    return session, reference


def run():
    session, reference = fixtures()
    bad_reference = timed_tau_bounds(generate_tagged(0.004, seed=332))
    return (evaluate(session, reference, 10), evaluate(session, reference, 10, esr=1.04),
            evaluate(session, reference, 10, esr=1), evaluate(session, reference, 61),
            evaluate(session, bad_reference, 10))


if __name__ == "__main__":
    for result in run():
        print(f"CP.4: {result}")
