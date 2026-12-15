"""EE MENTORSHIP - BAI 329 - CO.4: TIMING BOUNDS THROUGH THE HEALTH CHAIN.

BUOC 1 - HOP CONG CU
  Independent STEP acquisition -> CN precision gate -> calibrated physical
  tau interval -> SEPARATE pulse acquisition with its OWN origin/sample
  errors -> CO physical-time bounds -> CK PASS/FAIL/UNCERTAIN classifier.
  Fixtures share an injected stable clock scale across acquisitions, with
  different trigger errors. Outer intervals permit this correlation.

BUOC 2 - BAI TOAN TU LAM
  Predict healthy40mF/.5ohm, high-ESR40mF/1.04ohm, boundary40mF/1ohm,
  low-C28mF/.8ohm outcomes. Explain why unresolved calibration must block
  pulse acquisition rather than report a component failure.

BUOC 3 - PHONG VE
  Bounded timing now applies to calibration AND pulse within the declared
  tag model. Neither hardware timing quality nor voltage/current/one-pole
  assumptions are measured here. No real stimulus, no drift/ringing/slew
  model, no RMS hard-bound conversion or physical validation. CPU/RAM O(N).

BUOC 4 - KIEM CHUNG VA GIT
  Verify truth containment, threshold ambiguity and blocked acquisition;
  update curriculum indexes then commit/push four lessons.
  Timing: https://www.analog.com/media/en/training-seminars/tutorials/MT-007.pdf
  RC: https://www.analog.com/en/resources/analog-dialogue/articles/front-end-amp-and-rc-filter-design.html
"""

from dataclasses import dataclass
from timecal_edge_timestamp_windows import generate_tagged
from timecal_edge_precision_gate import assess_calibration
from pulsetime_edge_tagged_capture import generate_timed
from pulsetime_edge_health_bounds import timed_health_bounds
from pulse_edge_bounded_health_gate import HealthBounds, classify


@dataclass(frozen=True)
class ClockHealth:
    name: str
    bounds: HealthBounds | None
    status: str


def run():
    results = []
    cases = (("healthy", 0.040, 0.5, {}), ("high-ESR", 0.040, 1.04, {}),
             ("boundary", 0.040, 1.0, {}), ("low-C", 0.028, 0.8, {}),
             ("broad-calibration", 0.040, 0.5, {"edge_bound": 0.0003, "sample_bound": 0.0001}),
             ("incompatible-calibration", 0.040, 0.5, {"slow_fraction": 0.2}))
    for name, capacitance, esr, kwargs in cases:
        calibration = assess_calibration(generate_tagged(**kwargs))
        if calibration.status != "READY":
            results.append(ClockHealth(name, None, calibration.status))
            continue
        interval = calibration.interval
        pulse = generate_timed(capacitance, esr, edge_error=-15e-6)
        bounds = timed_health_bounds(pulse, tau_low=interval.low, tau_high=interval.high)
        results.append(ClockHealth(name, bounds, classify(bounds)))
    return tuple(results)


if __name__ == "__main__":
    results = run()
    assert [r.status for r in results] == ["PASS", "FAIL", "UNCERTAIN", "FAIL",
                                           "TIMING_UNRESOLVED", "CALIBRATION_REJECTED"]
    for result in results:
        print(f"CO.4: {result}")
