"""EE MENTORSHIP - BAI 300 - CH.3: PERSISTED FAULT-WINDOW PAYLOAD.

BUOC 1 - HOP CONG CU
  Payload: little-endian uint16 count, roi count CF encoded frames18 bytes.
  17-record CG window can 2+17*18=308 bytes. CH journal payload max481
  (reserve full last page cho marker), nen count 1..26 (470 bytes).
  Empty window bi reject.
  unpack_window validate exact length, moi frame CRC/schema va CF Timeline
  sequence/cadence100us; gap allowed, duplicate/reversed timing bi reject.
  pack_window dung cung validation truoc khi goi journal append.

BUOC 2 - BAI TOAN TU LAM
  Tinh payload/slot overhead. CRC32 cua journal va CRC16 cua frame bao ve
  nhung phan nao? Tai sao CRC-valid duplicate van phai bi loai?

BUOC 3 - PHONG VE
  Day la ordered diagnostic-window codec; khong bat buoc phai co expiry
  flag (cho phep baseline snapshot). Cadence/session assumptions tu CF.
  Gioi han 26 records co y de fit teaching sector512; khong encode Python
  object/pickle. CPU/RAM O(count), count bounded. No hardware persistence.

BUOC 4 - KIEM CHUNG VA GIT
  Test count/length, inner CRC, sequence/time validation, wrap va bounds.
  Source binary layout: https://docs.python.org/3.11/library/struct.html
"""

import struct
from trace_edge_binary_crc_frame import Frame,SIZE,decode
from trace_edge_sequence_timeline import Timeline


def unpack_window(payload):
    if not isinstance(payload,(bytes,bytearray)) or len(payload)<2:
        raise ValueError("Window requires count header")
    count=struct.unpack("<H",payload[:2])[0]
    if not 1<=count<=26 or len(payload)!=2+count*SIZE:
        raise ValueError("Window count/length mismatch")
    timeline=Timeline()
    frames=[]
    for offset in range(2,len(payload),SIZE):
        frame=decode(payload[offset:offset+SIZE])
        if not timeline.accept(frame):
            raise ValueError("Window sequence/timestamp contract violated")
        frames.append(frame)
    return tuple(frames)


def pack_window(frames):
    if not 1<=len(frames)<=26 or not all(isinstance(frame,Frame) for frame in frames):
        raise ValueError("Need 1..26 validated frames")
    payload=struct.pack("<H",len(frames))+b"".join(frame.encode() for frame in frames)
    unpack_window(payload)
    return payload


if __name__=="__main__":
    payload=pack_window(tuple(Frame(k,k*100,0,0) for k in range(17)))
    print(f"CH.3: 17-record payload={len(payload)} bytes")
