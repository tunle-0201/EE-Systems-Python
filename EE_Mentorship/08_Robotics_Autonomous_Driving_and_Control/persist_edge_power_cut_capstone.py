"""EE MENTORSHIP - BAI 301 - CH.4: EXHAUSTIVE POWER-CUT JOURNAL CHECK.

BUOC 1 - HOP CONG CU
  Lay CE/CF capture, CG FaultWindow freeze 17 records quanh lease expiry.
  Seed journal voi 2 previous baseline windows -> active generation1,
  inactive slot cung da tung ghi (de exercise torn erase, khong chi blank).
  Append new fault payload308 bytes: erase512 + body(11+308+4) + marker1
  =836 byte actions. Thu cut budget 0..836 (837 cases), moi case reboot
  tu media image, recover va decode. Require old gen1 HOAC new gen2,
  khong mixed/partial record; marker written last -> final budget returns new.

BUOC 2 - BAI TOAN TU LAM
  Viet checker truoc implementation: old snapshot khong duoc bi erase khi
  update new. Thu bo commit marker check de thay vi sao CRC-only chua la
  transaction completion contract.

BUOC 3 - PHONG VE
  Exhaustive chi tren byte-prefix CH model, KHONG tren analog power cuts
  hay real NOR indeterminate pages. Actual hardware can brownout policy,
  device-specific recovery va testing. Flash write o offline worker SAU
  capture, khong chen erase/program vao PI task. Latency/WCET/endurance
  chua model. Dataset capture O(ticks); storage2x512 bytes + bounded payload.

BUOC 4 - KIEM CHUNG VA GIT
  Test all cut budgets, valid-window recovery, CRC fallback; update indexes
  va commit/push CH.4. Source recovery limitations:
  https://community.infineon.com/t5/Knowledge-Base-Articles/Recover-Flash-Devices-when-Power-Failure-or-Reset-Happens-During-a-Program-or/ta-p/248567
"""

from dataclasses import dataclass
from trace_edge_servo_telemetry_capstone import capture
from log_edge_fault_window_recorder import FaultWindow
from persist_edge_nor_flash_model import NorFlash,PowerLoss
from persist_edge_two_slot_journal import Journal
from persist_edge_fault_window_codec import pack_window,unpack_window


@dataclass(frozen=True)
class CutAudit:
    cuts: int
    old_recovered: int
    new_recovered: int
    byte_actions: int
    payload_bytes: int
    window_records: int


def audit(base_image,new_payload):
    previous=Journal(NorFlash(base_image)).recover()
    if previous is None:
        raise ValueError("Audit needs an existing committed baseline")
    complete=NorFlash(base_image)
    latest=Journal(complete).append(new_payload)
    actions=complete.actions
    old_count=new_count=0
    for cut in range(actions+1):
        flash=NorFlash(base_image)
        flash.arm_cut(cut)
        try:
            Journal(flash).append(new_payload)
        except PowerLoss:
            pass
        recovered=Journal(NorFlash(flash.image())).recover()
        if recovered==previous:
            old_count+=1
        elif recovered==latest:
            new_count+=1
        else:
            raise AssertionError(f"Partial/mixed snapshot at cut {cut}")
        unpack_window(recovered.payload)
    return CutAudit(actions+1,old_count,new_count,actions,len(new_payload),len(unpack_window(new_payload)))


def run():
    _,frames=capture()
    recorder=FaultWindow()
    for frame in frames:
        recorder.observe(frame)
    if not recorder.complete:
        raise RuntimeError("Need completed diagnostic window")
    flash=NorFlash()
    journal=Journal(flash)
    journal.append(pack_window(frames[:17]))
    journal.append(pack_window(frames[17:34]))
    return audit(flash.image(),pack_window(recorder.records))


def demo():
    result=run()
    assert result.cuts==837 and result.old_recovered==836 and result.new_recovered==1
    print(f"CH.4: {result}")


if __name__=="__main__":
    demo()
