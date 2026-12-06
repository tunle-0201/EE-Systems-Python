"""EE MENTORSHIP - BAI 296 - CG.3: BOUNDED PRE/POST-FAULT RECORDER.

BUOC 1 - HOP CONG CU
  FaultWindow(pre=8,post=8) giu last 8 accepted CF frames truoc trigger.
  First flags bit0=1 -> copy prehistory + trigger, roi giu NEXT 8 accepted
  frames va freeze. Total max pre+1+post=17 records, khong auto-rearm.
  observe(frame) phai duoc goi SAU CRC/schema/sequence validation.
  Before trigger, deque(maxlen=pre) bo oldest; queue CG.1 thi drop newest:
  hai retention policy phuc vu hai muc dich khac nhau.

BUOC 2 - BAI TOAN TU LAM
  Neu gap sequence 15 records, '8 pre + 8 post' co con la window 1.6 ms
  khong? Thu trigger truoc khi du 8 prehistory records.

BUOC 3 - PHONG VE
  Window la accepted-record count, KHONG fixed duration khi packet loss.
  Receiver trigger muon hon true fault khi overload; full stream khong
  duoc phuc hoi tu window. Khong persistence/power-fail flash guarantee.
  Snapshot giu immutable Frame references; CPU O(pre) chi tai trigger,
  moi tick khac O(1); RAM O(pre+post), moi bound 0..1024.

BUOC 4 - KIEM CHUNG VA GIT
  Test eviction, early trigger, post count va freeze; commit CG.3.
  Source deque retention: https://docs.python.org/3.11/library/collections.html#collections.deque
"""

from collections import deque
from trace_edge_binary_crc_frame import Frame


class FaultWindow:
    def __init__(self,pre=8,post=8):
        if any(type(v) is not int or not 0<=v<=1024 for v in (pre,post)):
            raise ValueError("Pre/post counts must be 0..1024")
        self.history=deque(maxlen=pre)
        self.post=post
        self.records=[]
        self.triggered=self.complete=False
        self.remaining=0

    def observe(self,frame):
        if not isinstance(frame,Frame):
            raise ValueError("Need validated immutable Frame")
        if self.complete:
            return
        if not self.triggered:
            if frame.flags&1:
                self.records=list(self.history)+[frame]
                self.history.clear()
                self.triggered=True
                self.remaining=self.post
                self.complete=self.remaining==0
            else:
                self.history.append(frame)
        else:
            self.records.append(frame)
            self.remaining-=1
            self.complete=self.remaining==0


if __name__=="__main__":
    recorder=FaultWindow(pre=2,post=1)
    for k in range(6):
        recorder.observe(Frame(k,k*100,0,0,int(k>=3)))
    print(f"CG.3: frozen sequence window={[frame.sequence for frame in recorder.records]}")
