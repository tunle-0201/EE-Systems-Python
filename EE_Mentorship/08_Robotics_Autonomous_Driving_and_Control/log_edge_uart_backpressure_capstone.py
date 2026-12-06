"""EE MENTORSHIP - BAI 297 - CG.4: SERVO LOGGER UNDER UART BACKPRESSURE.

BUOC 1 - HOP CONG CU
  CE stalled servo tao 3000 snapshots/300 ms, 100 us cadence. Observer
  encode CF Frame roi push FIFO 16 records KHONG block. UART service
  independently trong moi interval 100 us, 115200 hoac 2000000 baud 8N1.
  Sequence tang ca khi drop. Receiver CF decoder/timeline -> CG fault window.
  Sau source stop, drain TX co gioi han 1 s, khong tao frame moi.
  So acquisition time first-expiry voi arrival time tai receiver (arrival
  rounded UP den cuoi service interval 100 us). Arrival KHONG rewrite timestamp.

BUOC 2 - BAI TOAN TU LAM
  Du doan link nao overload tu 180000 bytes/s offered load. Vi sao tang
  queue khong giai steady overload va con tang diagnostic latency?

BUOC 3 - PHONG VE
  Nonblocking chi la simulator policy; observer encoding/queue cost chua
  dua vao WCET. No actual UART/DMA/concurrent thread. Pipeline storage co
  queue16 + active frame1 + parser18 bytes + fault window17 records;
  source CE plant van giu command history O(ticks), KHONG claim toan app
  fixed RAM. Timeline khong the dem trailing dropped records sau last
  accepted sequence; producer dropped counter moi cho actual loss total.
  Recorder window do theo received frames, khong elapsed-time window.

BUOC 4 - KIEM CHUNG VA GIT
  Test bit budget, drop ownership, fixed window, slow/fast links va servo
  result invariance; update indexes, commit/push CG.4.
  Sources: https://www.freertos.org/Documentation/02-Kernel/04-API-references/06-Queues/03-xQueueSend
  https://www.microchip.com/content/dam/mchp/documents/OTH/ProductDocuments/ReferenceManuals/60001107H.pdf
"""

from dataclasses import dataclass
from fixed_edge_signed_q_arithmetic import round_ratio
from runtime_edge_deadline_servo_capstone import run as servo_run
from runtime_edge_wrapping_microsecond_timer import elapsed
from trace_edge_binary_crc_frame import Frame
from trace_edge_bounded_stream_decoder import StreamDecoder
from trace_edge_sequence_timeline import Timeline
from log_edge_bounded_record_queue import BoundedRecordQueue
from log_edge_uart_bit_budget import UART8N1
from log_edge_fault_window_recorder import FaultWindow


@dataclass(frozen=True)
class LoggerResult:
    baud: int
    produced: int
    received: int
    dropped: int
    observed_missing: int
    queue_high_water: int
    first_expiry_acquired_us: int | None
    first_expiry_arrived_us: int | None
    frozen_records: int
    window_span_us: int
    drain_us: int


def run(baud):
    queue=BoundedRecordQueue(16)
    link=UART8N1(baud)
    decoder=StreamDecoder()
    timeline=Timeline()
    recorder=FaultWindow()
    produced=0
    arrival=None
    start=0xffff0000

    def receive(chunk,arrival_us):
        nonlocal arrival
        for frame in decoder.feed(chunk):
            if timeline.accept(frame):
                if frame.flags&1 and arrival is None:
                    arrival=arrival_us
                recorder.observe(frame)

    def observer(timestamp,command,velocity,expired):
        nonlocal produced
        numerator,denominator=(velocity*1e6).as_integer_ratio()
        frame=Frame((65520+produced)&0xffff,timestamp,command,
                    round_ratio(numerator,denominator),int(expired))
        queue.push(frame.encode())
        produced+=1
        receive(link.advance(100,queue),produced*100)

    source=servo_run(stall=True,start=start,observer=observer)
    drain_us=0
    while len(queue) or link.busy:
        if drain_us>=1_000_000:
            raise RuntimeError("Bounded drain deadline exceeded")
        drain_us+=100
        receive(link.advance(100,queue),300000+drain_us)
    if decoder.buffer or not recorder.complete:
        raise RuntimeError("Incomplete stream or fault window")
    window_span=elapsed(recorder.records[-1].timestamp_us,recorder.records[0].timestamp_us)
    result=LoggerResult(baud,produced,timeline.accepted,queue.dropped,timeline.missing,
                        queue.high_water,timeline.first_expiry_us,arrival,
                        len(recorder.records),window_span,drain_us)
    return source,result


def demo():
    slow_source,slow=run(115200)
    fast_source,fast=run(2000000)
    assert slow_source==fast_source
    assert slow.dropped>0 and fast.dropped==0 and fast.received==3000
    assert slow.first_expiry_arrived_us>fast.first_expiry_arrived_us
    assert slow.frozen_records==fast.frozen_records==17
    print(f"CG.4: slow: {slow}")
    print(f"CG.4: fast: {fast}")


if __name__=="__main__":
    demo()
