"""EE MENTORSHIP - BAI 317 - CL.4: FILTER-AWARE CAPACITOR DIAGNOSTICS.

BUOC 1 - HOP CONG CU
  Four synthetic cases: healthy C40mF/R.5, hidden-high-ESR40mF/1.04,
  boundary40mF/1, low-C28mF/.8. All tau3ms, actual/nominal I .0996/.1A,
  100 bounded-noise ADC samples. Independent tau calibration[2.8,3.2]ms.
  Compare late-line point-only threshold with corrected point and CL.3
  bounds classified by CK C_min32mF/R_max1ohm. Noisy boundary remains
  UNCERTAIN; hidden ESR can appear below limit in raw settled ramp.

BUOC 2 - BAI TOAN TU LAM
  Tai sao wait8tau va fitresidual nho van khong sua ESR raw? Thu tau
  calibration sai de thay gioi han cua measurement-model compensation.

BUOC 3 - PHONG VE
  Passive software study, no physical stimulus/device write/auto-rearm.
  One-pole model, initial steady condition, current/C/R priors va tau
  bounds phai hop le. Extra poles, nonlinear ADC kickback, settling drift
  va timestamp uncertainty chua model. 'Health' la teaching policy.
  CPU/RAM O(samples); khong hardware qualification hay statistical CI.

BUOC 4 - KIEM CHUNG VA GIT
  Run exact-filter tests, model-bound coverage va4 scenario decisions;
  update indexes va commit/push CL.4.
  Sources: https://www.analog.com/en/resources/analog-dialogue/articles/front-end-amp-and-rc-filter-design.html
  https://www.analog.com/en/resources/analog-dialogue/articles/practical-filter-design-precision-adcs.html
"""

from dataclasses import dataclass
from afe_edge_exact_ramp_filter import generate_filtered
from afe_edge_settled_ramp_compensation import fit_filtered
from afe_edge_calibrated_health_bounds import filtered_bounds
from pulse_edge_bounded_health_gate import HealthBounds,classify


@dataclass(frozen=True)
class FilteredHealth:
    name: str
    raw_esr: float
    corrected_esr: float
    raw_point_pass: bool
    interval: HealthBounds
    status: str
    retained_samples: int


def run():
    results=[]
    for name,capacitance,esr in (("healthy",0.04,0.5),("hidden-high-ESR",0.04,1.04),
                                 ("boundary",0.04,1.0),("low-C",0.028,0.8)):
        data=generate_filtered(capacitance,esr)
        fitted=fit_filtered(data)
        interval=filtered_bounds(data)
        raw_pass=fitted.raw.capacitance>=0.032 and fitted.raw.esr<=1.0
        results.append(FilteredHealth(name,fitted.raw.esr,fitted.corrected_esr,raw_pass,
                                      interval,classify(interval),fitted.samples))
    return tuple(results)


def demo():
    results=run()
    assert [result.status for result in results]==["PASS","FAIL","UNCERTAIN","FAIL"]
    assert results[1].raw_point_pass and results[1].corrected_esr>1
    for result in results:
        print(f"CL.4: {result}")


if __name__=="__main__":
    demo()
