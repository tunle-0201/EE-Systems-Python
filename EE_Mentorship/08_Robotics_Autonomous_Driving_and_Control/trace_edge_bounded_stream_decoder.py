"""EE MENTORSHIP - BAI 291 - CF.2: BOUNDED STREAM RESYNCHRONIZATION.

BUOC 1 - HOP CONG CU
  Serial/TCP read chunks khong dong nghia frame boundaries. feed(bytes)
  tra list Frame da validate. Nhan tung byte, giu prefix magic va toi da
  SIZE=18 bytes. Du frame thi decode CRC/schema; fail -> bo 1 byte roi
  tim lai magic, thanh cong -> consume 18 bytes.
  discarded_bytes la so bytes bo de resync; rejected_candidates la so
  magic-aligned 18-byte candidates fail, KHONG la exact corrupt-frame count.
  buffered partial frame duoc giu cho lan feed sau; khong pad o EOF.

BUOC 2 - BAI TOAN TU LAM
  Cat frame thanh chunks 1/2/7 bytes; ghep nhieu frames cung chunk. Chen
  garbage/mat byte/CRC error va kiem tra frame ke tiep co decode duoc khong.

BUOC 3 - PHONG VE
  Internal buffer O(SIZE), output list O(number of decoded frames) moi call;
  caller can feed bounded chunks de gioi han ca output memory. Magic co
  the xuat hien trong payload; CRC false accept van co the. Decoder khong
  tu bo duplicate/reorder va khong dieu khien actuator. CPU O(bytes*SIZE)
  voi SIZE co dinh, khong unbounded backlog buffer hay native UART driver.

BUOC 4 - KIEM CHUNG VA GIT
  Test every chunk split, resync, embedded magic va long garbage bound.
  Source framing primitives: https://docs.python.org/3.11/library/struct.html
"""

from trace_edge_binary_crc_frame import MAGIC,SIZE,decode


class StreamDecoder:
    def __init__(self):
        self.buffer=bytearray()
        self.discarded_bytes=0
        self.rejected_candidates=0
        self.peak_buffered=0

    def feed(self,data):
        if not isinstance(data,(bytes,bytearray)):
            raise ValueError("Input chunk must be bytes")
        frames=[]
        for byte in data:
            self.buffer.append(byte)
            self.peak_buffered=max(self.peak_buffered,len(self.buffer))
            while len(self.buffer)>=2:
                if self.buffer[:2]!=MAGIC:
                    del self.buffer[0]
                    self.discarded_bytes+=1
                    continue
                if len(self.buffer)<SIZE:
                    break
                try:
                    frame=decode(self.buffer)
                except ValueError:
                    self.rejected_candidates+=1
                    del self.buffer[0]
                    self.discarded_bytes+=1
                    continue
                frames.append(frame)
                self.buffer.clear()
        return frames


if __name__=="__main__":
    decoder=StreamDecoder()
    decoder.feed(b"garbage"*1000)
    print(f"CF.2: buffered={len(decoder.buffer)}, peak={decoder.peak_buffered}, discarded={decoder.discarded_bytes}")
