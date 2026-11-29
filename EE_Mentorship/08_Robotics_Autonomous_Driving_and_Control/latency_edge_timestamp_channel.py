"""EE MENTORSHIP - BAI 265 - BZ.1: TIMESTAMPED DELAY/REORDER CHANNEL.

BUOC 1 - HOP CONG CU
  Sample co acquisition time t_acq; release=t_send+delay. KHONG doi t_acq
  thanh arrival time. Heap luu (release,sequence,ForceFrame), sequence pha hoa.
  TimestampChannel.send(now,frame,delay) xep hang; receive(now) lay cac frame
  da den, tra mau t_acq MOI NHAT, discard cac mau cu/replay, giu backlog con lai.
  capacity=128 gioi han so frame dang bay; discarded dem frame bi bo/coalesced.

BUOC 2 - BAI TOAN TU LAM
  Gui A(t_acq=0, delay=20 ms), B(t_acq=1 ms, delay=1 ms). Tu du doan frame
  nhan luc 2 ms va 20 ms; tai sao A den sau khong duoc lam feedback quay lui?

BUOC 3 - PHONG VE
  Deterministic simulation, khong socket, CRC hay real scheduler. Dropout
  do caller khong send; delay khong dong nghia timestamp duoc cap nhat.
  receive phai dung clock khong giam. Heap CPU O(log capacity)/send; RAM
  O(capacity), chua co concurrency hay lock-free guarantees.

BUOC 4 - KIEM CHUNG VA GIT
  Chay demo/test delivery order va bounds; commit/push BZ.1.
  Nguon delay: https://www.mathworks.com/help/control/ug/analyzing-control-systems-with-delays.html
"""

import heapq
import math
from contact_edge_force_sensor_calibration import ForceFrame


class TimestampChannel:
    def __init__(self,capacity: int=128):
        if not isinstance(capacity,int) or capacity<1:
            raise ValueError("capacity phai nguyen duong")
        self.capacity=capacity
        self.pending=[]
        self.sequence=self.discarded=0
        self.last_delivered=self.last_poll=None

    def send(self,now: float,frame: ForceFrame,delay: float):
        if not all(math.isfinite(v) for v in (now,frame.acquired_at,delay)) or delay<0 or frame.acquired_at>now:
            raise ValueError("Channel timestamp/delay khong hop le")
        release=now+delay
        if not math.isfinite(release):
            raise ValueError("Release time tran")
        if len(self.pending)>=self.capacity:
            raise OverflowError("Channel capacity exhausted")
        heapq.heappush(self.pending,(release,self.sequence,frame))
        self.sequence+=1

    def receive(self,now: float) -> ForceFrame | None:
        if not math.isfinite(now) or (self.last_poll is not None and now<self.last_poll):
            raise ValueError("Poll clock khong duoc giam")
        self.last_poll=now
        selected=None
        ready=0
        while self.pending and self.pending[0][0]<=now+1e-12:
            _,_,frame=heapq.heappop(self.pending)
            ready+=1
            if self.last_delivered is not None and frame.acquired_at<=self.last_delivered:
                continue
            if selected is None or frame.acquired_at>selected.acquired_at:
                selected=frame
        self.discarded+=ready-(1 if selected is not None else 0)
        if selected is not None:
            self.last_delivered=selected.acquired_at
        return selected


if __name__=="__main__":
    channel=TimestampChannel()
    channel.send(0,ForceFrame(0,1000),0.020)
    channel.send(0.001,ForceFrame(0.001,1001),0.001)
    assert channel.receive(0.002).code==1001
    assert channel.receive(0.020) is None
    print(f"BZ.1: old out-of-order sample discarded={channel.discarded}")
