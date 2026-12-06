"""EE MENTORSHIP - BAI 294 - CG.1: NONBLOCKING DROP-NEW RECORD QUEUE.

BUOC 1 - HOP CONG CU
  Producer CF tao frame 18 bytes moi 100 us = 180000 bytes/s.
  BoundedRecordQueue(capacity=16) giu FIFO complete records. push(record)
  tra False NGAY khi full, drop NEW record, khong overwrite old record.
  Producer sequence van tang khi drop de receiver thay gap sau do.
  attempted=accepted+dropped; high_water<=capacity. pop() tra None khi rong.
  Payload bound=capacity*18 bytes, chua tinh Python object overhead.

BUOC 2 - BAI TOAN TU LAM
  UART 115200/10=11520 bytes/s. Backlog tang (180000-11520) bytes/s;
  tinh vi sao queue 16 records chi bu duoc burst ngan, khong sua overload.

BUOC 3 - PHONG VE
  Model single-thread deterministic, KHONG lock-free/SPSC atomic API.
  Validate complete encoded size, copy bytearray de caller khong doi
  queued payload. CRC validation van o receiver CF. No block/sleep/retry.
  Full queue khong duoc feed nguoc vao servo control decision.
  CPU O(18) push/O(1) pop, RAM O(capacity*18), capacity 1..4096.

BUOC 4 - KIEM CHUNG VA GIT
  Test FIFO, drop-new, counters va ownership; commit CG.1.
  Source zero-block-time concept: https://www.freertos.org/Documentation/02-Kernel/04-API-references/06-Queues/03-xQueueSend
"""

from collections import deque
from trace_edge_binary_crc_frame import SIZE


class BoundedRecordQueue:
    def __init__(self,capacity=16):
        if type(capacity) is not int or not 1<=capacity<=4096:
            raise ValueError("Capacity must be 1..4096 records")
        self.capacity=capacity
        self.records=deque()
        self.attempted=self.accepted=self.dropped=self.high_water=0

    def __len__(self):
        return len(self.records)

    def push(self,record):
        if not isinstance(record,(bytes,bytearray)) or len(record)!=SIZE:
            raise ValueError("Queue requires one 18-byte encoded record")
        self.attempted+=1
        if len(self.records)==self.capacity:
            self.dropped+=1
            return False
        self.records.append(bytes(record))
        self.accepted+=1
        self.high_water=max(self.high_water,len(self.records))
        return True

    def pop(self):
        return self.records.popleft() if self.records else None


if __name__=="__main__":
    queue=BoundedRecordQueue(2)
    for k in range(3):
        queue.push(bytes([k])*SIZE)
    print(f"CG.1: attempted={queue.attempted}, accepted={queue.accepted}, dropped={queue.dropped}")
