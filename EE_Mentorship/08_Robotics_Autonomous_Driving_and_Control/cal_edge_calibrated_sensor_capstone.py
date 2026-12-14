"""EE MENTORSHIP - BAI 321 - CM.4: STEP CALIBRATION BEFORE C/ESR HEALTH.

BUOC 1 - HOP CONG CU
  Separate calibration dataset feeds CM.2 point fit and CM.3 bounds.
  CL compensation gets midpoint/low/high tau; CL transient bound uses
  calibrated upper tau. Capacitor pulse is a DIFFERENT acquisition.
  Cases: healthy sensor tau3ms/R.5; sensor tau4.2ms with capR1.04;
  calibration slow-mixture20% tau12ms + fast3ms (model mismatch).
  Model-incompatible calibration -> CALIBRATION_REJECTED, do not produce
  a component health PASS. Same sensor dynamics must remain during pulse.

BUOC 2 - BAI TOAN TU LAM
  Compare learned tau interval with previous fixed[2.8,3.2]ms assumption.
  Why must you not fit tau and capacitor parameters from one ramp then
  treat them as independent calibration evidence?

BUOC 3 - PHONG VE
  Synthetic offline calibration, no physical step/device write. ADC error,
  exact-time, stable session/common offset and one-pole assumptions apply.
  Empty interval detects this constructed mismatch, not every extra pole.
  Nonempty interval does not establish hardware validity/traceability.
  CPU/RAM O(samples),15 calibration +100 pulse samples per accepted case.

BUOC 4 - KIEM CHUNG VA GIT
  Run fit/bounded-consistency and calibration-to-health tests; update
  indexes va commit/push CM.4.
  Sources: https://www.analog.com/en/resources/design-notes/settling-time-calculator-tutorial.html
  https://www.analog.com/en/resources/analog-dialogue/articles/front-end-amp-and-rc-filter-design.html
"""

from dataclasses import dataclass
from cal_edge_step_response_capture import generate_step
from cal_edge_log_decay_fit import fit_step
from cal_edge_tau_feasibility_bounds import bound_tau
from afe_edge_exact_ramp_filter import generate_filtered
from afe_edge_settled_ramp_compensation import fit_filtered
from afe_edge_calibrated_health_bounds import filtered_bounds
from pulse_edge_bounded_health_gate import classify


@dataclass(frozen=True)
class CalibrationResult:
    name: str
    point_tau: float
    tau_low: float | None
    tau_high: float | None
    corrected_esr: float | None
    health: str


def run():
    results=[]
    for name,tau,esr,mixture in (("healthy",0.003,0.5,0.0),
                                ("changed-tau/high-ESR",0.0042,1.04,0.0),
                                ("extra-exponential",0.003,0.5,0.2)):
        calibration=generate_step(tau,slow_fraction=mixture)
        point=fit_step(calibration)
        try:
            interval=bound_tau(calibration)
        except ValueError:
            results.append(CalibrationResult(name,point.tau,None,None,None,"CALIBRATION_REJECTED"))
            continue
        pulse=generate_filtered(0.04,esr,tau=tau)
        estimate=fit_filtered(pulse,interval.midpoint,interval.low,interval.high)
        health_interval=filtered_bounds(pulse,tau_low=interval.low,tau_high=interval.high)
        results.append(CalibrationResult(name,point.tau,interval.low,interval.high,
                                         estimate.corrected_esr,classify(health_interval)))
    return tuple(results)


def demo():
    results=run()
    assert [result.health for result in results]==["PASS","FAIL","CALIBRATION_REJECTED"]
    for result in results:
        print(f"CM.4: {result}")


if __name__=="__main__":
    demo()
