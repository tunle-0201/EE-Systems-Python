"""EE MENTORSHIP - BAI 308 - CJ.3: CONSERVATIVE ESR ENERGY SCREEN.

BUOC 1 - HOP CONG CU
  P_in=P_out/eta, floor=minimum permitted TERMINAL voltage.
  Khi terminal>=floor thi I<=P_in/floor, ESR loss<=R*(P_in/floor)^2.
  Capacitor voltage can giu cao hon terminal floor:
    Vc_cut=floor+R*P_in/floor
    available=0.5*C_lower*max(0,Vc_start^2-Vc_cut^2)
    required=margin*duration*(P_in+R*(P_in/floor)^2)
  Gate require P_in*R<floor^2 de floor nam tren fold branch, start>Vc_cut,
  qualified=True va available>=required. Day la SUFFICIENT bound cho ideal
  constant-ESR/P model, co the reject model van chay du thoi gian.

BUOC 2 - BAI TOAN TU LAM
  So bound nay voi CI R=0. Tai sao chi cong energy ESR loss ma van dung
  Vc_floor=terminal floor se overestimate usable capacitor energy?

BUOC 3 - PHONG VE
  C_lower/Vstart_low/ESR_high/Pout_high/eta_low phai la bounds hop le.
  Voltage sensor error, ESR spectrum/temperature, converter dynamics va
  current limit chua model. Float evaluation khong interval-arithmetic proof.
  Khong claim hardware safety/qualification; CPU/RAM O(1).

BUOC 4 - KIEM CHUNG VA GIT
  Test ESR0 limit, cutoff, conservative monotonicity va invalid parameters.
  Source ESR hold-up concept: https://www.analog.com/en/resources/technical-articles/replace-batteries-in-power-ride-through-applications-with-robust-supercaps.html
"""

from dataclasses import dataclass
import math
from hold_edge_capacitor_energy import HoldUpCapacitor


@dataclass(frozen=True)
class ESRBudget:
    capacitor_cutoff: float
    available_j: float
    required_j: float
    allowed: bool


def screen(capacitance,voltage,esr,duration,*,power=0.5,efficiency=0.85,
           floor=2.7,margin=1.1,qualified=True):
    cap=HoldUpCapacitor(capacitance,voltage)
    if not all(math.isfinite(v) for v in (esr,duration,power,efficiency,floor,margin)):
        raise ValueError("Finite bounds required")
    if not (0<=esr<=100 and 0<duration<=10 and 0<power<=1000 and 0<efficiency<=1
            and 0<floor<=100 and 1<=margin<=10) or type(qualified) is not bool:
        raise ValueError("ESR budget parameters outside bounds")
    input_power=power/efficiency
    cutoff=floor+esr*input_power/floor
    available=0.5*capacitance*max(0,voltage**2-cutoff**2)
    required=margin*duration*(input_power+esr*(input_power/floor)**2)
    allowed=qualified and input_power*esr<floor**2 and voltage>cutoff and available>=required
    return ESRBudget(cutoff,available,required,allowed)


if __name__=="__main__":
    for capacitance in (0.016,0.032):
        print(f"CJ.3: C_lower={capacitance} F: {screen(capacitance,3.2,1.0,0.0358)}")
