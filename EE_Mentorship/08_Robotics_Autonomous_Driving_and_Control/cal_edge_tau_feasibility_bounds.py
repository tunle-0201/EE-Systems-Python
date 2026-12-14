"""EE MENTORSHIP - BAI 320 - CM.3: BOUNDED STEP-CONSISTENT TAU INTERVAL.

BUOC 1 - HOP CONG CU
  A=Vpre-Vfinal, d_i=y_i-Vfinal; each difference uncertainty +/-2u.
  With true q_i=exp(-t_i/tau), conservative ratio bounds:
    q_low=(d_i-2u)/(A+2u); q_high=(d_i+2u)/(A-2u)
  Intersect q interval with (0,1). Tau=-t/log(q) is increasing in q.
  q_low<=0 gives tau_low0; q_high>=1 gives tau_high infinity (no bound).
  Intersect ALL per-sample tau intervals. Empty intersection -> reject
  data/model compatibility. Finite positive final bounds required for CL.
  Use interval midpoint as nominal tau for compensation; CM.2 estimate
  remains diagnostic and does not override bounded-consistency rejection.

BUOC 2 - BAI TOAN TU LAM
  Tau3ms with known u: compute first/last sample constraints. Test sum of
  two exponentials: why can a plausible log fit still be incompatible?

BUOC 3 - PHONG VE
  Nonempty interval is NECESSARY bounded compatibility, not proof that a
  one-pole model is true. Shared amplitude/final-level correlations are
  ignored conservatively, so bounds may be loose. Error bound/exact-time
  assumptions and one stable calibration session required. Float math is
  not directed-rounding certification. CPU O(N), RAM O(1) after validation.

BUOC 4 - KIEM CHUNG VA GIT
  Test truth containment, wider errors, incompatible shape va weak data.
  Source step model: https://www.analog.com/en/resources/analog-dialogue/articles/front-end-amp-and-rc-filter-design.html
"""

from dataclasses import dataclass
import math
from cal_edge_log_decay_fit import validate_step


@dataclass(frozen=True)
class TauBounds:
    low: float
    high: float
    samples: int

    @property
    def midpoint(self):
        return (self.low+self.high)/2


def bound_tau(data):
    samples=validate_step(data)
    uncertainty=2*data.voltage_error_bound
    amplitude=data.pre_voltage-data.final_voltage
    low,high=0.0,math.inf
    for time,voltage in samples:
        difference=voltage-data.final_voltage
        q_low=(difference-uncertainty)/(amplitude+uncertainty)
        q_high=(difference+uncertainty)/(amplitude-uncertainty)
        if q_low>=1 or q_high<=0 or q_low>q_high:
            raise ValueError("Step incompatible with positive exponential decay")
        sample_low=0.0 if q_low<=0 else -time/math.log(q_low)
        sample_high=math.inf if q_high>=1 else -time/math.log(q_high)
        low,high=max(low,sample_low),min(high,sample_high)
        if low>high:
            raise ValueError("No common tau matches all bounded observations")
    if not 0<low<=high<=0.1 or not math.isfinite(high):
        raise ValueError("Cannot resolve finite tau interval in teaching domain")
    return TauBounds(low,high,len(samples))


if __name__=="__main__":
    from cal_edge_step_response_capture import generate_step
    print(f"CM.3: {bound_tau(generate_step())}")
