"""EE MENTORSHIP - BAI 306 - CJ.1: CONSTANT-POWER LOAD THROUGH ESR.

BUOC 1 - HOP CONG CU
  Vc la ideal capacitor voltage, R la ESR, P la CONVERTER INPUT power.
    Vterminal=Vc-R*I; P=Vterminal*I
    discriminant=Vc^2-4*R*P
    I=2*P/(Vc+sqrt(discriminant))   (lower-current branch)
    Vterminal=(Vc+sqrt(discriminant))/2; loss=R*I^2
  Cach rationalized nay tranh cancellation khi R gan0. R=0 thi I=P/Vc.
  P>0 va discriminant<=0 -> LoadCollapse, khong silently sqrt clamp.

BUOC 2 - BAI TOAN TU LAM
  Vc=3.3, R=1 ohm, P=.5/.9 W: tinh current, terminal drop va loss.
  Du energy trong C co giup vuot instantaneous power limit Vc^2/(4R)?

BUOC 3 - PHONG VE
  Algebraic branch la quasistatic model, KHONG proof converter dynamic
  stability. Chua current limit, input impedance bandwidth, ESL, thermal
  ESR/aging hay device dropout. P=0 cho current0; finite teaching bounds.
  ESR o low frequency phai phu hop application, khong lay tuy y tu spec.

BUOC 4 - KIEM CHUNG VA GIT
  Test power/voltage identities, R=0/tinyR va fold boundary; commit CJ.1.
  Source ESR/constant-power concepts: https://www.analog.com/en/resources/technical-articles/replace-batteries-in-power-ride-through-applications-with-robust-supercaps.html
"""

from dataclasses import dataclass
import math


class LoadCollapse(ValueError):
    pass


@dataclass(frozen=True)
class OperatingPoint:
    current: float
    terminal: float
    loss: float


def operating_point(voltage,esr,input_power):
    if not all(math.isfinite(v) for v in (voltage,esr,input_power)):
        raise ValueError("Finite circuit parameters required")
    if not 0<=voltage<=100 or not 0<=esr<=100 or not 0<=input_power<=1000:
        raise ValueError("Circuit parameters outside teaching bounds")
    if input_power==0:
        return OperatingPoint(0.0,voltage,0.0)
    discriminant=voltage**2-4*esr*input_power
    if discriminant<=0:
        raise LoadCollapse("No admissible lower-current operating branch")
    terminal=(voltage+math.sqrt(discriminant))/2
    current=input_power/terminal
    return OperatingPoint(current,terminal,esr*current**2)


if __name__=="__main__":
    print(f"CJ.1: {operating_point(3.3,1.0,0.5/0.9)}")
