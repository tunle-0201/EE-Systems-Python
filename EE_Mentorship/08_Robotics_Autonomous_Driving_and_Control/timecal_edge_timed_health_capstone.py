"""EE MENTORSHIP - BAI 325 - CN.4: TIMING-AWARE CALIBRATION TO HEALTH.

BUOC 1 - HOP CONG CU
  CN.1 bounds physical time, CN.2 encloses tau, CN.3 applies precision
  policy. Only READY calibration supplies CL tau midpoint/low/high.
  Four fixtures: healthy3ms/R.5, changed4.2ms/R1.04, broad timing budget,
  and weighted extra exponential20%/12ms. Calibration step and capacitor
  pulse are separate datasets, same stable frontend dynamics assumed.

BUOC 2 - BAI TOAN TU LAM
  Before running, predict which cases produce health decisions. Why must
  a calibration rejection never be reported as a failing capacitor?

BUOC 3 - PHONG VE
  Timing uncertainty handled for STEP CALIBRATION ONLY. Separate capacitor
  pulse still uses CL exact-time assumptions (e.g. independent ideal lab
  timebase); do not claim end-to-end clock-error coverage for shared-clock
  hardware. No RMS jitter-to-hard-bound conversion or physical stimulus.
  No adaptive policy tuning after observing health. CPU/RAM O(N).

BUOC 4 - KIEM CHUNG VA GIT
  Verify PASS/FAIL/TIMING_UNRESOLVED/CALIBRATION_REJECTED and ensure both
  blocked cases skip pulse measurement. Update index, commit and push.
  Source timing context: https://www.analog.com/media/en/training-seminars/tutorials/MT-007.pdf
"""

from dataclasses import dataclass
from timecal_edge_timestamp_windows import generate_tagged
from timecal_edge_precision_gate import assess_calibration
from afe_edge_exact_ramp_filter import generate_filtered
from afe_edge_settled_ramp_compensation import fit_filtered
from afe_edge_calibrated_health_bounds import filtered_bounds
from pulse_edge_bounded_health_gate import classify


@dataclass(frozen=True)
class TimedHealth:
    name: str
    tau_low: float | None
    tau_high: float | None
    relative_width: float | None
    corrected_esr: float | None
    status: str


def run():
    results = []
    cases = (("healthy", 0.003, 0.5, {}),
             ("changed-tau/high-ESR", 0.0042, 1.04, {}),
             ("broad-timing", 0.003, 0.5, {"edge_bound": 0.0003, "sample_bound": 0.0001}),
             ("extra-exponential", 0.003, 0.5, {"slow_fraction": 0.2}))
    for name, tau, esr, kwargs in cases:
        gate = assess_calibration(generate_tagged(tau, **kwargs))
        interval = gate.interval
        low, high = (None, None) if interval is None else (interval.low, interval.high)
        if gate.status != "READY":
            results.append(TimedHealth(name, low, high, gate.relative_width, None, gate.status))
            continue
        pulse = generate_filtered(0.04, esr, tau=tau)
        estimate = fit_filtered(pulse, interval.midpoint, low, high)
        bounds = filtered_bounds(pulse, tau_low=low, tau_high=high)
        results.append(TimedHealth(name, low, high, gate.relative_width,
                                   estimate.corrected_esr, classify(bounds)))
    return tuple(results)


if __name__ == "__main__":
    results = run()
    assert [r.status for r in results] == ["PASS", "FAIL", "TIMING_UNRESOLVED", "CALIBRATION_REJECTED"]
    for result in results:
        print(f"CN.4: {result}")
