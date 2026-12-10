"""EE MENTORSHIP - BAI 309 - CJ.4: ESR HOLD-UP CORNER SCREENING.

BUOC 1 - HOP CONG CU
  Reuse CI flash timing:308-byte payload -> duration35.8ms incl2ms reserve.
  Compare nominal C20mF/40mF. Finite grid: C factor .8/1, Vstart3.2/3.3,
  R .1/.5/1 ohm, Pout .4/.5 W, eta .85/.9 ->48 cases moi nominal C.
  Run RK4 at50us; stop first terminal<2.7V or algebraic collapse. Check
  total cap energy=load+ESR loss+remaining. Event time resolution50us.
  Compare CI ideal budget voi CJ bound using C_lower=.8*C, Vlow3.2,
  Rhigh1, Pout_high.5, eta_low.85, margin1.1, same35.8ms duration.

BUOC 2 - BAI TOAN TU LAM
  Du doan vi sao ideal model chap nhan20mF nhung ESR model co corner fail.
  Thu ESR0 va giam timestep. Tai sao all48 cases pass van chua la proof
  cho real capacitor/converter hay moi gia tri giua cac corners?

BUOC 3 - PHONG VE
  Synthetic component/load range, KHONG recommendation mua tu hay rating
  cua chip that. Conservative formula chi dung trong declared model;
  finite-grid simulation khong hardware guarantee. Khong ghi flash/device;
  chi validate power envelope cho planned duration, journal CH khong doi.
  CPU O(cases*steps), RAM O(1) per case, results O(cases).

BUOC 4 - KIEM CHUNG VA GIT
  Test operating point, analytic limit, energy identity, conservative gate
  va finite-grid outcomes; update indexes va commit/push CJ.4.
  Sources: https://www.analog.com/en/resources/technical-articles/replace-batteries-in-power-ride-through-applications-with-robust-supercaps.html
  https://www.eaton.com/us/en-us/products/electronic-components/topics/supercapacitor-applications-guide.html
"""

from dataclasses import dataclass
import itertools
import math
from hold_edge_flash_energy_budget import plan
from esr_edge_constant_power_operating_point import operating_point,LoadCollapse
from esr_edge_discharge_energy_observer import ESRDischarge
from esr_edge_conservative_commit_budget import screen


@dataclass(frozen=True)
class CaseResult:
    survived: bool
    min_terminal: float
    elapsed_s: float
    energy_residual: float


def simulate(capacitance,voltage,esr,power,efficiency,duration,dt=0.00005):
    if not all(math.isfinite(v) for v in (power,efficiency,duration,dt)):
        raise ValueError("Finite simulation parameters required")
    if not 0<power<=1000 or not 0<efficiency<=1 or not 0<duration<=0.1 or not 1e-6<=dt<=0.001:
        raise ValueError("Simulation parameters outside teaching bounds")
    cap=ESRDischarge(capacitance,voltage,esr)
    input_power=power/efficiency
    elapsed=0.0
    try:
        minimum=operating_point(voltage,esr,input_power).terminal
        if minimum<2.7:
            return CaseResult(False,minimum,0.0,0.0)
        while duration-elapsed>1e-12:
            point=cap.step(input_power,min(dt,duration-elapsed))
            elapsed+=min(dt,duration-elapsed)
            minimum=min(minimum,point.terminal)
            if minimum<2.7:
                return CaseResult(False,minimum,elapsed,cap.energy_residual)
    except LoadCollapse:
        return CaseResult(False,0.0,elapsed,cap.energy_residual)
    return CaseResult(True,minimum,elapsed,cap.energy_residual)


@dataclass(frozen=True)
class CornerReport:
    nominal_capacitance: float
    ideal_allowed: bool
    esr_allowed: bool
    survivors: int
    cases: int
    min_terminal: float
    max_energy_residual: float


def evaluate(nominal):
    duration=plan(308,nominal,3.2,True,efficiency=0.85).duration_s
    cases=tuple(simulate(nominal*factor,voltage,esr,power,efficiency,duration)
                for factor,voltage,esr,power,efficiency in itertools.product(
                    (0.8,1.0),(3.2,3.3),(0.1,0.5,1.0),(0.4,0.5),(0.85,0.9)))
    ideal=plan(308,nominal,3.2,True,efficiency=0.85)
    conservative=screen(nominal*0.8,3.2,1.0,duration)
    return CornerReport(nominal,ideal.allowed,conservative.allowed,
                        sum(case.survived for case in cases),len(cases),
                        min(case.min_terminal for case in cases),
                        max(abs(case.energy_residual) for case in cases))


def run():
    return tuple(evaluate(capacitance) for capacitance in (0.020,0.040))


def demo():
    small,large=run()
    assert small.ideal_allowed and not small.esr_allowed and small.survivors<small.cases
    assert large.esr_allowed and large.survivors==large.cases
    for result in (small,large):
        print(f"CJ.4: {result}")


if __name__=="__main__":
    demo()
