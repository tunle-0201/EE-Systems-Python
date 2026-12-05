"""EE MENTORSHIP - BAI 293 - CF.4: CRC STREAM & SERVO FAULT FORENSICS.

BUOC 1 - HOP CONG CU
  Capture CE stalled servo truoc plant step moi 100 us: 3000 snapshots.
  Observer nhan primitive values, khong duoc mutate servo state. Sequence
  start=65520; clock start=0xffff0000: ca sequence/timer deu wrap.
  Encode 18 bytes/record, clean stream 54000 bytes. Data rate 180 kB/s;
  UART 8N1 can it nhat 1.8 Mbaud truoc overhead, chua la hardware logger.
  Faulty transport: drop indices 10/11/100; flip payload bit tai 400/1022;
  duplicate index500; prepend garbage; deliver chunks 1/2/7/31 bytes.
  CRC/schema decode truoc sequence/timeline accept. Index1022 la first
  actual expiry flag, nen receiver chi thay expiry o index1023 (102.3 ms).

BUOC 2 - BAI TOAN TU LAM
  Du doan accepted/missing/duplicates, so observed fault muon bao nhieu.
  Tai sao command va true velocity co the khac zero/zero sau fault?

BUOC 3 - PHONG VE
  Day la passive forensic capture, khong feed log nguoc vao controller.
  Timestamp tai acquisition, khong phai arrival time; simulator observer
  overhead chua duoc tinh vao execution budget. Velocity field chi co do
  phan giai 1 um/s, khong dung de assert exact plant trajectory.
  CRC khong authentication, first OBSERVED fault khong la exact actual
  fault khi mat frame. Dataset/returned frames O(records), decoder buffer
  <=18 bytes; khong claim full hardware bounded-memory implementation.

BUOC 4 - KIEM CHUNG VA GIT
  Test wire layout/CRC, bounded parser, gap/timing/duplicates va capture
  khong doi ket qua CE; update indexes va commit/push CF.4.
  Sources: https://docs.python.org/3.11/library/struct.html
  https://docs.python.org/3.11/library/binascii.html#binascii.crc_hqx
  https://www.rfc-editor.org/rfc/rfc1982.html
"""

from dataclasses import dataclass
from fixed_edge_signed_q_arithmetic import round_ratio
from runtime_edge_deadline_servo_capstone import run as servo_run
from trace_edge_binary_crc_frame import Frame,SIZE
from trace_edge_bounded_stream_decoder import StreamDecoder
from trace_edge_sequence_timeline import Timeline


def capture():
    frames=[]
    def observer(timestamp,command,velocity,expired):
        numerator,denominator=(velocity*1e6).as_integer_ratio()
        frames.append(Frame((65520+len(frames))&0xffff,timestamp,command,
                            round_ratio(numerator,denominator),int(expired)))
    source=servo_run(stall=True,start=0xffff0000,observer=observer)
    return source,tuple(frames)


def transport(frames,damaged=False):
    if type(damaged) is not bool:
        raise ValueError("damaged must be boolean")
    stream=bytearray(b"\x00\xffNOISE" if damaged else b"")
    for index,frame in enumerate(frames):
        if damaged and index in (10,11,100):
            continue
        encoded=bytearray(frame.encode())
        if damaged and index in (400,1022):
            encoded[11]^=1
        stream.extend(encoded)
        if damaged and index==500:
            stream.extend(encoded)
    return bytes(stream)


@dataclass(frozen=True)
class TelemetryResult:
    accepted: int
    missing: int
    duplicates: int
    rejected_candidates: int
    first_observed_expiry_us: int | None
    nonzero_after_expiry: int
    peak_buffered: int


def analyze(stream):
    decoder=StreamDecoder()
    timeline=Timeline()
    cursor=chunk_index=0
    while cursor<len(stream):
        size=(1,2,7,31)[chunk_index%4]
        for frame in decoder.feed(stream[cursor:cursor+size]):
            timeline.accept(frame)
        cursor+=size
        chunk_index+=1
    if decoder.buffer:
        raise ValueError("Transport ended with trailing partial/garbage bytes")
    return TelemetryResult(timeline.accepted,timeline.missing,timeline.duplicates,
                           decoder.rejected_candidates,timeline.first_expiry_us,
                           timeline.nonzero_after_expiry,decoder.peak_buffered)


def run():
    source,frames=capture()
    clean=analyze(transport(frames))
    damaged=analyze(transport(frames,True))
    return source,clean,damaged


def demo():
    source,clean,damaged=run()
    assert source.expiry_us==clean.first_observed_expiry_us==102200
    assert (clean.accepted,clean.missing)==(3000,0)
    assert (damaged.accepted,damaged.missing,damaged.duplicates)==(2995,5,1)
    assert damaged.first_observed_expiry_us==102300 and damaged.nonzero_after_expiry==0
    assert clean.peak_buffered<=SIZE and damaged.peak_buffered<=SIZE
    print(f"CF.4: clean: {clean}")
    print(f"CF.4: damaged: {damaged}")


if __name__=="__main__":
    demo()
