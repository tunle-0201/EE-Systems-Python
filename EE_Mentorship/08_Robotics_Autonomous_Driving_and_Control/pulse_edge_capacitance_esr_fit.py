"""EE MENTORSHIP - BAI 311 - CK.2: CENTERED LINE FIT FOR C & ESR.

BUOC 1 - HOP CONG CU
  Model Vloaded=intercept+slope*t. Centered least squares:
    slope=sum((t-mean_t)*(v-mean_v))/sum((t-mean_t)^2)
    intercept=mean_v-slope*mean_t
    C_hat=-I_nominal/slope
    R_hat=(Vpre-intercept)/I_nominal
  Extrapolate intercept ve pulse t=0 de bo capacitor droop truoc sample
  dau tien. R=(Vpre-Vfirst)/I se bias khi first sample co delay.
  residual_rms la line-fit residual, KHONG current-calibration uncertainty.

BUOC 2 - BAI TOAN TU LAM
  Tu fit no-noise line va so ESR naive dung sample1ms. Doi actual current
  nhung giu I_nominal de thay estimate bias du line residual rat nho.

BUOC 3 - PHONG VE
  5..512 ordered samples, span>=1us, time0..1s. Require negative slope
  va nonnegative ESR; invalid fit reject, khong clamp physical parameters.
  Common constant voltage offset cancels, ADC gain/offset drift khong.
  C/R interpretation chi dung declared ideal pulse model. CPU/RAM O(N).

BUOC 4 - KIEM CHUNG VA GIT
  Test exact line, delayed-sample correction, current mismatch va bad data.
  Source physical measurement: https://www.ti.com/lit/an/sdaa084/sdaa084.pdf
"""

from dataclasses import dataclass
import math


def validate(data):
    if not math.isfinite(data.nominal_current) or not 0<data.nominal_current<=1 or not math.isfinite(data.pre_voltage):
        raise ValueError("Invalid current or pre-pulse voltage")
    samples=tuple(data.samples)
    if not 5<=len(samples)<=512:
        raise ValueError("Need 5..512 pulse samples")
    if not all(math.isfinite(t) and math.isfinite(v) and 0<=t<=1 for t,v in samples):
        raise ValueError("Finite sample values and time0..1s required")
    if any(right[0]<=left[0] for left,right in zip(samples,samples[1:])) or samples[-1][0]-samples[0][0]<1e-6:
        raise ValueError("Times must increase with at least1us total span")
    return samples


@dataclass(frozen=True)
class PulseFit:
    capacitance: float
    esr: float
    slope: float
    intercept: float
    residual_rms: float


def fit(data):
    samples=validate(data)
    n=len(samples)
    mean_t=sum(t for t,_ in samples)/n
    mean_v=sum(v for _,v in samples)/n
    denominator=sum((t-mean_t)**2 for t,_ in samples)
    slope=sum((t-mean_t)*(v-mean_v) for t,v in samples)/denominator
    intercept=mean_v-slope*mean_t
    if not math.isfinite(slope) or slope>=0:
        raise ValueError("Need negative discharge slope")
    capacitance=-data.nominal_current/slope
    esr=(data.pre_voltage-intercept)/data.nominal_current
    if not all(math.isfinite(v) for v in (capacitance,esr,intercept)) or capacitance<=0 or esr<0:
        raise ValueError("Unphysical pulse estimate")
    residual=math.sqrt(sum((v-intercept-slope*t)**2 for t,v in samples)/n)
    return PulseFit(capacitance,esr,slope,intercept,residual)


if __name__=="__main__":
    from pulse_edge_capacitor_measurement import generate
    print(f"CK.2: {fit(generate())}")
