"""EE MENTORSHIP - BAI 319 - CM.2: LOG-DECAY TAU POINT ESTIMATE.

BUOC 1 - HOP CONG CU
  For step down: d(t)=y(t)-y_final=A*exp(-t/tau), so
    log(d)=log(A)-t/tau.
  Centered line fit on t/log(d) yields slope s<0, tau_hat=-1/s.
  Only fit samples d>10*u (difference error bound2u, signal>5x bound),
  require >=5 retained samples. log RMS la fit diagnostic, khong tau bound.
  pre/final levels are separate measurements; final uncertainty affects
  every transformed sample and can bias log-fit, especially near floor.

BUOC 2 - BAI TOAN TU LAM
  Fit exact3ms fixture, roi add final-level error. Tai sao transformed
  additive voltage noise khong con equal-variance in log domain?

BUOC 3 - PHONG VE
  Point estimate khong du de certify one-pole model hay calibration
  interval. CM.3 independently checks bounded consistency. No robust
  outlier/statistical confidence claim; time exact, offset constant.
  CPU/RAM O(samples), sample count5..512, times in (0,1]s increasing,
  total span>=1us; measured voltages in0..5V teaching domain.

BUOC 4 - KIEM CHUNG VA GIT
  Test exact exponential fit, common offset, weak signal va invalid times.
  Source exponential response: https://www.analog.com/en/resources/design-notes/settling-time-calculator-tutorial.html
"""

from dataclasses import dataclass
import math


def validate_step(data):
    if not all(math.isfinite(v) for v in (data.pre_voltage,data.final_voltage,data.voltage_error_bound)) or data.voltage_error_bound<0:
        raise ValueError("Finite calibration values and nonnegative error bound required")
    samples=tuple(data.samples)
    if not 5<=len(samples)<=512 or not all(math.isfinite(t) and math.isfinite(v) and 0<t<=1 for t,v in samples):
        raise ValueError("Need5..512 finite samples at times in (0,1]")
    if any(b[0]<=a[0] for a,b in zip(samples,samples[1:])):
        raise ValueError("Calibration times must strictly increase")
    if samples[-1][0]-samples[0][0]<1e-6 or not all(0<=v<=5 for v in (data.pre_voltage,data.final_voltage,*[v for _,v in samples])):
        raise ValueError("Need span>=1us and voltage0..5V")
    if data.pre_voltage-data.final_voltage<=4*data.voltage_error_bound:
        raise ValueError("Step amplitude cannot resolve calibration")
    return samples


@dataclass(frozen=True)
class DecayFit:
    tau: float
    amplitude: float
    log_rms: float
    retained: int


def fit_step(data):
    samples=validate_step(data)
    transformed=tuple((t,math.log(v-data.final_voltage)) for t,v in samples
                      if v-data.final_voltage>10*data.voltage_error_bound)
    if len(transformed)<5:
        raise ValueError("Too few above-noise decay samples")
    mean_t=sum(t for t,_ in transformed)/len(transformed)
    mean_log=sum(v for _,v in transformed)/len(transformed)
    slope=sum((t-mean_t)*(v-mean_log) for t,v in transformed)/sum((t-mean_t)**2 for t,_ in transformed)
    if not math.isfinite(slope) or slope>=0:
        raise ValueError("Need negative log-decay slope")
    intercept=mean_log-slope*mean_t
    tau=-1/slope
    if not 0<tau<=0.1 or not math.isfinite(intercept) or intercept>math.log(10):
        raise ValueError("Point fit outside teaching tau/amplitude domain")
    rms=math.sqrt(sum((v-intercept-slope*t)**2 for t,v in transformed)/len(transformed))
    return DecayFit(tau,math.exp(intercept),rms,len(transformed))


if __name__=="__main__":
    from cal_edge_step_response_capture import generate_step
    print(f"CM.2: {fit_step(generate_step())}")
