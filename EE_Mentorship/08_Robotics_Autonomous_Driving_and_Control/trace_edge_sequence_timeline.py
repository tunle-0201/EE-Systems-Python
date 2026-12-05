"""EE MENTORSHIP - BAI 292 - CF.3: SEQUENCE GAPS & OBSERVED FAULT TIMELINE.

BUOC 1 - HOP CONG CU
  Fixed cadence 100 us, sequence uint16 va timestamp uint32 wrap rieng:
    seq_delta=(current-previous)&0xffff
  delta=0 -> duplicate; delta>=32768 -> old/ambiguous, khong accept.
  delta=1..32767 -> candidate forward. elapsed(timestamp) phai bang
  seq_delta*period. Sau accept, missing += seq_delta-1; time += elapsed.
  CRC khong chung minh timing dung: schema-valid nhung timestamp sai bi loai.
  first_expiry_us la thoi diem DAU TIEN receiver quan sat flag, tuong doi
  first accepted frame; lost frame co the lam no tre hon actual expiry.

BUOC 2 - BAI TOAN TU LAM
  Sequence 65535->0, timestamp qua wrap: co missing khong? Neu bo frame
  mang transition fault, co suy duoc exact fault time tu frame sau khong?

BUOC 3 - PHONG VE
  Require one session, fixed cadence va gap <32768 records; reboot/session
  identity chua duoc encode. Timestamp gaps phai <2^31 us (CE contract).
  CRC-valid forged/replayed session khong duoc
  authenticate. Duplicate/out-of-order/timing-error counters khong advance
  baseline. Expiry receiver latch chi de diagnostic; count nonzero command
  sau expiry, khong thay safety supervisor. CPU/RAM O(1).

BUOC 4 - KIEM CHUNG VA GIT
  Test gap, replay, timing reject, dual wrap va observed-vs-actual fault.
  Source serial arithmetic: https://www.rfc-editor.org/rfc/rfc1982.html
"""

from runtime_edge_wrapping_microsecond_timer import elapsed
from runtime_edge_periodic_deadline_gate import interval


class Timeline:
    def __init__(self,period_us=100):
        self.period=interval(period_us)
        self.last=None
        self.accepted=self.missing=self.duplicates=self.out_of_order=self.timing_errors=0
        self.time_us=0
        self.first_expiry_us=None
        self.nonzero_after_expiry=0

    def accept(self,frame):
        delta_time=0
        delta=1
        if self.last is not None:
            delta=(frame.sequence-self.last.sequence)&0xffff
            if delta==0:
                self.duplicates+=1
                return False
            if delta>=32768:
                self.out_of_order+=1
                return False
            try:
                delta_time=elapsed(frame.timestamp_us,self.last.timestamp_us)
            except ValueError:
                self.timing_errors+=1
                return False
            if delta_time!=delta*self.period:
                self.timing_errors+=1
                return False
        self.time_us+=delta_time
        self.missing+=delta-1
        self.accepted+=1
        self.last=frame
        if frame.flags&1 and self.first_expiry_us is None:
            self.first_expiry_us=self.time_us
        if self.first_expiry_us is not None and frame.command_code!=0:
            self.nonzero_after_expiry+=1
        return True


if __name__=="__main__":
    from trace_edge_binary_crc_frame import Frame
    timeline=Timeline()
    timeline.accept(Frame(65535,0xfffffff0,0,0))
    timeline.accept(Frame(1,184,0,0))
    print(f"CF.3: accepted={timeline.accepted}, missing={timeline.missing}, elapsed={timeline.time_us} us")
