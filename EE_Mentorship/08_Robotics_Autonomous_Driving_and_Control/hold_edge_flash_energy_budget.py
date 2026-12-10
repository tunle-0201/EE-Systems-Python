"""EE MENTORSHIP - BAI 304 - CI.3: PRE-COMMIT ENERGY BUDGET.

BUOC 1 - HOP CONG CU
  CH body_bytes=header11+payload+CRC4; pages=ceil(body_bytes/16).
  Configurable TIMING EXAMPLE: sector erase25ms, page program0.4ms,
  marker page0.4ms, other compute/readback reserve2ms.
    duration=erase+(pages+1)*page+reserve
    required=margin*P*duration/eta
    available=0.5*C_nominal*(1-C_tolerance)*max(0,V^2-V_floor^2)
  plan() accept chi khi power-good da qualify va available>=required.
  308-byte payload: pages21, duration35.8ms including reserve.

BUOC 2 - BAI TOAN TU LAM
  C=10mF/20mF, tolerance20%, V3.3->2.7, P=.5W, eta=.9, margin1.1:
  tinh available14.4/28.8mJ vs required21.8778mJ. Voltage du khong dong
  nghia capacitor co du energy de hoan thanh transaction.

BUOC 3 - PHONG VE
  Input durations/load phai la upper bounds that neu muon hardware
  assurance; vi du nay KHONG measured WCET/datasheet flash timing.
  C tolerance chi mot phan uncertainty; chua ESR/aging/P/voltage error,
  current limit hay regulator dropout. Gate khong bao dam khi assumptions
  sai; CH journal van can recovery. CPU/RAM O(1), no real device write.

BUOC 4 - KIEM CHUNG VA GIT
  Test page rounding, energy units, threshold decision va input bounds.
  Source capacitor sizing: https://www.ti.com/lit/ta/ssztbp1/ssztbp1.pdf
"""

from dataclasses import dataclass
import math
from hold_edge_capacitor_energy import HoldUpCapacitor
from persist_edge_nor_flash_model import NorFlash
from persist_edge_two_slot_journal import HEADER,MAX_PAYLOAD


@dataclass(frozen=True)
class FlashTiming:
    erase_s: float=0.025
    page_s: float=0.0004
    reserve_s: float=0.002

    def __post_init__(self):
        if not all(math.isfinite(v) for v in (self.erase_s,self.page_s,self.reserve_s)):
            raise ValueError("Finite timing required")
        if not 0<self.erase_s<=1 or not 0<self.page_s<=0.1 or not 0<=self.reserve_s<=1:
            raise ValueError("Timing outside teaching bounds")


@dataclass(frozen=True)
class EnergyPlan:
    pages: int
    duration_s: float
    available_j: float
    required_j: float
    allowed: bool


def plan(payload_size,capacitance,voltage,qualified,*,tolerance=0.2,power=0.5,
         efficiency=0.9,margin=1.1,floor=2.7,timing=FlashTiming()):
    if type(payload_size) is not int or not 0<=payload_size<=MAX_PAYLOAD or type(qualified) is not bool:
        raise ValueError("Invalid payload size or qualification flag")
    if not all(math.isfinite(v) for v in (tolerance,power,efficiency,margin)):
        raise ValueError("Finite budget parameters required")
    if not 0<=tolerance<1 or not 0<power<=1000 or not 0<efficiency<=1 or not 1<=margin<=10:
        raise ValueError("Budget parameters outside bounds")
    cap=HoldUpCapacitor(capacitance,voltage)
    available=cap.energy_to(floor)*(1-tolerance)
    body_bytes=HEADER.size+payload_size+4
    pages=(body_bytes+NorFlash.PAGE-1)//NorFlash.PAGE
    duration=timing.erase_s+(pages+1)*timing.page_s+timing.reserve_s
    required=margin*power*duration/efficiency
    return EnergyPlan(pages,duration,available,required,qualified and available>=required)


if __name__=="__main__":
    for capacitance in (0.010,0.020):
        print(f"CI.3: C={capacitance} F: {plan(308,capacitance,3.3,True)}")
