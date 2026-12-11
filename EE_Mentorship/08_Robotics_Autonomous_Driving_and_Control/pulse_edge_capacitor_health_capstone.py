"""EE MENTORSHIP - BAI 313 - CK.4: PULSE IDENTIFICATION TO HOLD-UP BUDGET.

BUOC 1 - HOP CONG CU
  Four SYNTHETIC components: healthy C40mF/R.5ohm; low-C28mF/R1.3;
  high-ESR40mF/R1.4; boundary32mF/R1. Current nominal .1A, actual .0996A
  (within +/-1% instrument limit), bounded voltage noise+ADC quantization.
  CK.2 OLS gives point estimates; CK.3 bounds give PASS/FAIL/UNCERTAIN.
  Only PASS allowed to request CJ screen with C_low/R_high, separate
  declared rail lower bound3.2V, Pout.5W/eta_low.85, duration35.8ms.
  Pulse is40ms offline; do not schedule disruptive measurement in servo ISR.

BUOC 2 - BAI TOAN TU LAM
  Compare point estimate vs truth (unknown to estimator) and bounds. Tai
  sao near-threshold component phai UNCERTAIN du point estimate co ve tot?

BUOC 3 - PHONG VE
  No real hardware stimulus, no certification of capacitor health/lifetime.
  Datasheet-dependent acceptable C/ESR/voltage thresholds chua duoc chon.
  Bounds exact-time/ideal-line/common-offset assumptions khong bao
  converter dynamics/aging or measurement transients. CJ budget retains
  its static-ESR model limits. No gain/device write or auto-rearm.
  CPU/RAM O(samples),40 samples/case; standard library only.

BUOC 4 - KIEM CHUNG VA GIT
  Test physics, independent line fixture, bounds coverage and 4 scenarios;
  update indexes, commit/push CK.4.
  Source pulse measurements: https://www.ti.com/lit/an/sdaa084/sdaa084.pdf
"""

from dataclasses import dataclass
from pulse_edge_capacitor_measurement import generate
from pulse_edge_capacitance_esr_fit import fit
from pulse_edge_bounded_health_gate import bounds,classify,HealthBounds
from esr_edge_conservative_commit_budget import screen


@dataclass(frozen=True)
class HealthResult:
    name: str
    estimated_c: float
    estimated_r: float
    interval: HealthBounds
    status: str
    commit_allowed: bool


def run():
    results=[]
    for name,capacitance,esr in (("healthy",0.040,0.5),("low-C",0.028,1.3),
                                  ("high-ESR",0.040,1.4),("boundary",0.032,1.0)):
        data=generate(capacitance,esr)
        estimate=fit(data)
        interval=bounds(data)
        status=classify(interval)
        budget=screen(interval.c_low,3.2,interval.r_high,0.0358,qualified=status=="PASS")
        results.append(HealthResult(name,estimate.capacitance,estimate.esr,interval,status,budget.allowed))
    return tuple(results)


def demo():
    results=run()
    assert [result.status for result in results]==["PASS","FAIL","FAIL","UNCERTAIN"]
    assert [result.commit_allowed for result in results]==[True,False,False,False]
    for result in results:
        print(f"CK.4: {result}")


if __name__=="__main__":
    demo()
