"""EE MENTORSHIP - BAI 305 - CI.4: LAST-GASP JOURNAL ENERGY GATE.

BUOC 1 - HOP CONG CU
  Reuse CG FaultWindow from CE/CF capture and CH journal. Seed one old
  baseline snapshot on stable supply. Then supply removed: actual capacitor
  C=10mF or20mF, V=3.3, P=.5W, eta=.9. Compare ungated10mF, gated10mF,
  gated20mF. CI.3 plans with C lower bound -20%, margin1.1 and reserve2ms.
  TimedFlash splits configured erase/page duration over CH byte actions;
  before EACH byte consume energy and sample power-good. Rail<=2.7V
  -> PowerLoss before byte, reboot from media image, recover old/new.
  Actual simulated flash operation time excludes unused2ms planning reserve.

BUOC 2 - BAI TOAN TU LAM
  Predict budget reject vs brownout vs committed. Tai sao readable CRC va
  valid power-good luc bat dau chua du de chung minh write se hoan thanh?

BUOC 3 - PHONG VE
  Ideal capacitor/load + byte-prefix NOR fault model; not actual chip or
  hardware brownout assurance. Durations are teaching configuration. Real
  flash interrupted pages can be indeterminate (CH sources). No ESR, ADC
  voltage errors, aging, MCU cache/WIP/WEL or watchdog integration. Flash
  worker offline after capture, not PI ISR. Power-good is sampled policy;
  no autonomous hardware comparator. Capture O(ticks), flash1024 bytes.

BUOC 4 - KIEM CHUNG VA GIT
  Run analytic energy tests and three recovery scenarios, update indexes,
  commit/push CI.4. Sources:
  https://www.ti.com/lit/ta/ssztbp1/ssztbp1.pdf
  https://www.analog.com/en/resources/analog-dialogue/articles/voltage-supervisors-address-power-supply-noise-and-glitches.html
"""

from dataclasses import dataclass
from trace_edge_servo_telemetry_capstone import capture
from log_edge_fault_window_recorder import FaultWindow
from persist_edge_nor_flash_model import NorFlash,PowerLoss
from persist_edge_two_slot_journal import Journal
from persist_edge_fault_window_codec import pack_window,unpack_window
from hold_edge_capacitor_energy import HoldUpCapacitor
from hold_edge_power_good_qualifier import PowerGood
from hold_edge_flash_energy_budget import FlashTiming,plan


class TimedFlash(NorFlash):
    def __init__(self,image,capacitor,monitor,timing=FlashTiming()):
        super().__init__(image)
        self.capacitor,self.monitor,self.timing=capacitor,monitor,timing
        self.byte_s=None
        self.elapsed_s=0.0

    def erase_sector(self,sector):
        self.byte_s=self.timing.erase_s/self.SECTOR
        return super().erase_sector(sector)

    def program(self,address,data):
        # Underlying method performs range/page/bit checks before any byte hook.
        if not isinstance(data,(bytes,bytearray)):
            raise ValueError("Program data must be bytes")
        self.byte_s=self.timing.page_s/max(1,len(data))
        return super().program(address,data)

    def _before_byte(self):
        self._power()
        if self.byte_s is None:
            raise RuntimeError("Operation timing not set")
        self.capacitor.consume(0.5,self.byte_s,0.9)
        self.elapsed_s+=self.byte_s
        if not self.monitor.sample(self.capacitor.voltage,200+round(self.elapsed_s*1e6)):
            self.powered=False
            raise PowerLoss("Supply crossed teaching brownout threshold")
        super()._before_byte()


@dataclass(frozen=True)
class LastGasp:
    capacitance_f: float
    gated: bool
    allowed: bool
    outcome: str
    recovered_generation: int
    final_voltage: float
    operation_ms: float
    byte_actions: int


def scenario(image,payload,capacitance,gated):
    if type(gated) is not bool:
        raise ValueError("gated must be boolean")
    cap=HoldUpCapacitor(capacitance)
    monitor=PowerGood()
    for now in (0,100,200):
        monitor.sample(cap.voltage,now)
    budget=plan(len(payload),capacitance,cap.voltage,monitor.good)
    flash=TimedFlash(image,cap,monitor)
    outcome="skipped"
    if not gated or budget.allowed:
        try:
            Journal(flash).append(payload)
            outcome="committed"
        except PowerLoss:
            outcome="brownout"
    recovered=Journal(NorFlash(flash.image())).recover()
    if recovered is None:
        raise AssertionError("Existing baseline snapshot lost")
    unpack_window(recovered.payload)
    return LastGasp(capacitance,gated,budget.allowed,outcome,recovered.generation,
                    cap.voltage,flash.elapsed_s*1000,flash.actions)


def run():
    _,frames=capture()
    recorder=FaultWindow()
    for frame in frames:
        recorder.observe(frame)
    flash=NorFlash()
    Journal(flash).append(pack_window(frames[:17]))
    payload=pack_window(recorder.records)
    return tuple(scenario(flash.image(),payload,capacitance,gated)
                 for capacitance,gated in ((0.010,False),(0.010,True),(0.020,True)))


def demo():
    results=run()
    assert [result.outcome for result in results]==["brownout","skipped","committed"]
    assert [result.recovered_generation for result in results]==[0,0,1]
    for result in results:
        print(f"CI.4: {result}")


if __name__=="__main__":
    demo()
