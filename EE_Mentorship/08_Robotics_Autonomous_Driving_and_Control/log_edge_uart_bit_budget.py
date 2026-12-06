"""EE MENTORSHIP - BAI 295 - CG.2: INTEGER UART 8N1 SERVICE MODEL.

BUOC 1 - HOP CONG CU
  8N1: 1 start+8 data+1 stop=10 line bits cho moi payload byte.
  18-byte CF frame can 180 bits: 1.5625 ms tai 115200 baud, 90 us tai 2M.
  advance(dt_us,queue) service trong interval dt_us, arrivals chi o DAU
  interval; tra bytes DA truyen XONG, giu partial-byte/frame state.
    numerator=old_fraction+baud*dt_us
    available_bits=numerator//1000000; fraction=numerator%1000000
  Fraction giu khi busy; IDLE bo het credit de khong bank bandwidth cu.

BUOC 2 - BAI TOAN TU LAM
  Sau 86 us o 115200 baud da xong byte dau chua? Thu 87 us. Tai sao
  chia floor(baud*dt/10) moi tick se danh mat fractional throughput?

BUOC 3 - PHONG VE
  Baud 1200..10000000; dt 1..1000000 us. Khong model parity/clock error,
  DMA/IRQ cost, CTS hay USB latency. Baud la line rate, khong payload rate.
  UART giu mot active frame ngoai queue; output memory O(bytes returned).
  Service order producer-then-transmit la contract cua simulator.
  CPU O(bytes completed+frames), RAM active 18 bytes + returned chunk.

BUOC 4 - KIEM CHUNG VA GIT
  Test exact bit budgets, chunk equivalence, idle credit va partial byte.
  Source: https://www.microchip.com/content/dam/mchp/documents/OTH/ProductDocuments/ReferenceManuals/60001107H.pdf
"""

class UART8N1:
    def __init__(self,baud):
        if type(baud) is not int or not 1200<=baud<=10_000_000:
            raise ValueError("Baud must be 1200..10000000")
        self.baud=baud
        self.fraction=0
        self.active=None
        self.index=self.bits_in_byte=0
        self.completed_bytes=0

    @property
    def busy(self):
        return self.active is not None

    def advance(self,dt_us,queue):
        if type(dt_us) is not int or not 1<=dt_us<=1_000_000:
            raise ValueError("Interval must be 1..1000000 us")
        # Reserve the active frame at interval start, even below one whole bit.
        if self.active is None:
            self.active=queue.pop()
            if self.active is None:
                self.fraction=0
                return b""
            self.index=self.bits_in_byte=0
        numerator=self.fraction+self.baud*dt_us
        available,self.fraction=divmod(numerator,1_000_000)
        output=bytearray()
        while available:
            if self.active is None:
                self.active=queue.pop()
                if self.active is None:
                    self.fraction=0
                    break
                self.index=self.bits_in_byte=0
            consumed=min(available,10-self.bits_in_byte)
            available-=consumed
            self.bits_in_byte+=consumed
            if self.bits_in_byte==10:
                output.append(self.active[self.index])
                self.completed_bytes+=1
                self.bits_in_byte=0
                self.index+=1
                if self.index==len(self.active):
                    self.active=None
        if self.active is None and not len(queue):
            self.fraction=0
        return bytes(output)


if __name__=="__main__":
    from log_edge_bounded_record_queue import BoundedRecordQueue
    from trace_edge_binary_crc_frame import SIZE
    queue=BoundedRecordQueue()
    queue.push(bytes(SIZE))
    link=UART8N1(115200)
    print(f"CG.2: payload bytes completed in 1000 us={len(link.advance(1000,queue))}")
