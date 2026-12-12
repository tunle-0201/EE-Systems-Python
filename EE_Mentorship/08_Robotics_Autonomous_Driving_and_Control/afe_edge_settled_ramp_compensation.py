"""EE MENTORSHIP - BAI 315 - CL.2: SETTLED WINDOW & RAMP-LAG CORRECTION.

BUOC 1 - HOP CONG CU
  Tau calibration PROVIDED independently: nominal3ms, upper3.2ms.
  settled_data() giu samples t>=8*tau_high, require5 samples toi thieu.
  CK fit line y=b_fit+s_fit*t sau settling. True pulse intercept:
    b_corrected=b_fit+s_fit*tau_est
    R_corrected=(Vpre-b_corrected)/I_nominal
  C point estimate van -I_nominal/s_fit. Tau_est phai nam trong calibration
  interval, khong fit tau tu cung ramp roi gia vo no independently known.

BUOC 2 - BAI TOAN TU LAM
  Fit late data ma KHONG correction, so voi correction. Tai sao cho doi
  nhieu hon chi bo exponential transient, khong bo steady ramp lag?

BUOC 3 - PHONG VE
  8 tau la window policy, khong khang dinh remaining transient bang0.
  CL.3 bound transient va tau uncertainty truoc health decision. Point fit
  residual khong la calibrated error bound. Extra poles/nonlinear settling,
  offset drift hay unknown pulse start time se pha model interpretation.
  CPU/RAM O(samples), no deconvolution of arbitrary hardware signal.

BUOC 4 - KIEM CHUNG VA GIT
  Test exact asymptotic line correction va settling window guards.
  Source settling context: https://www.analog.com/en/resources/analog-dialogue/articles/practical-filter-design-precision-adcs.html
"""

from dataclasses import dataclass,replace
import math
from pulse_edge_capacitance_esr_fit import fit,validate,PulseFit


def validate_tau(low,estimate,high):
    if not all(math.isfinite(v) for v in (low,estimate,high)) or not 0<low<=estimate<=high<=0.1:
        raise ValueError("Need 0<tau_low<=tau_est<=tau_high<=0.1")


def settled_data(data,tau_high=0.0032):
    validate_tau(tau_high,tau_high,tau_high)
    samples=tuple((t,v) for t,v in validate(data) if t>=8*tau_high)
    result=replace(data,samples=samples)
    validate(result)
    return result


@dataclass(frozen=True)
class CompensatedFit:
    raw: PulseFit
    corrected_esr: float
    samples: int


def fit_filtered(data,tau_est=0.003,tau_low=0.0028,tau_high=0.0032):
    validate_tau(tau_low,tau_est,tau_high)
    selected=settled_data(data,tau_high)
    raw=fit(selected)
    corrected=(data.pre_voltage-(raw.intercept+raw.slope*tau_est))/data.nominal_current
    if not math.isfinite(corrected) or corrected<0:
        raise ValueError("Unphysical compensated ESR")
    return CompensatedFit(raw,corrected,len(selected.samples))


if __name__=="__main__":
    from afe_edge_exact_ramp_filter import generate_filtered
    print(f"CL.2: {fit_filtered(generate_filtered())}")
