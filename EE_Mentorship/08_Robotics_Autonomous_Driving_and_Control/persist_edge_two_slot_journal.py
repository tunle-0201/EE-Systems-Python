"""EE MENTORSHIP - BAI 299 - CH.2: COPY-ON-WRITE TWO-SLOT JOURNAL.

BUOC 1 - HOP CONG CU
  Moi slot=1 sector512. Header <4sBIH: magic CHLG, version1, generation
  uint32, payload length uint16; sau payload la CRC32(header+payload).
  Last sector byte offset511 la commit marker: erased=0xff, committed=0.
  Marker nam page RIENG, ghi SAU readback verify body/CRC. Update chi erase
  INACTIVE slot, khong erase active record. Scan boot require marker+schema+CRC.
  recover chon modular generation moi hon, gap<2^31. Equal/half-range
  generations fail closed (raise), khong tu doan record nao moi.

BUOC 2 - BAI TOAN TU LAM
  Tu ve erase inactive -> header/payload/CRC -> readback -> marker. Cat
  nguon truoc marker va sau marker: boot nen tra old hay new payload?

BUOC 3 - PHONG VE
  Chi proof trong CH.1 byte-prefix fault model va single writer. CRC32
  khong authentication/absolute corruption guarantee. Real NOR torn-page
  recovery/durability, flush/status, endurance va brownout chua model.
  Marker rieng page tranh sua lai body page, khong tu chung minh hardware
  atomicity. RAM O(payload), scan 2 bounded sectors, no real flash writes.

BUOC 4 - KIEM CHUNG VA GIT
  Test alternating slots, corruption fallback, marker, generation wrap.
  Source two-page recovery concept (khong port algorithm): https://www.st.com/resource/en/application_note/an4894-how-to-use-eeprom-emulation-on-stm32-mcus-stmicroelectronics.pdf
"""

from dataclasses import dataclass
import binascii
import struct
from persist_edge_nor_flash_model import NorFlash

HEADER=struct.Struct("<4sBIH")
MAX_PAYLOAD=NorFlash.SECTOR-NorFlash.PAGE-HEADER.size-4


@dataclass(frozen=True)
class Record:
    slot: int
    generation: int
    payload: bytes


class Journal:
    def __init__(self,flash):
        if not isinstance(flash,NorFlash):
            raise ValueError("Need teaching NOR flash")
        self.flash=flash

    def _scan(self,slot):
        base=slot*NorFlash.SECTOR
        if self.flash.read(base+511,1)!=b"\x00":
            return None
        header=self.flash.read(base,HEADER.size)
        magic,version,generation,length=HEADER.unpack(header)
        if magic!=b"CHLG" or version!=1 or length>MAX_PAYLOAD:
            return None
        payload=self.flash.read(base+HEADER.size,length)
        stored=struct.unpack("<I",self.flash.read(base+HEADER.size+length,4))[0]
        if binascii.crc32(header+payload)!=stored:
            return None
        return Record(slot,generation,payload)

    def recover(self):
        records=[record for slot in (0,1) if (record:=self._scan(slot)) is not None]
        if len(records)<2:
            return records[0] if records else None
        delta=(records[1].generation-records[0].generation)&0xffffffff
        if delta in (0,1<<31):
            raise ValueError("Ambiguous journal generation ordering")
        return records[1] if delta<(1<<31) else records[0]

    def append(self,payload):
        if not isinstance(payload,(bytes,bytearray)) or len(payload)>MAX_PAYLOAD:
            raise ValueError("Payload exceeds journal capacity")
        payload=bytes(payload)
        active=self.recover()
        slot=0 if active is None else 1-active.slot
        generation=0 if active is None else (active.generation+1)&0xffffffff
        header=HEADER.pack(b"CHLG",1,generation,len(payload))
        body=header+payload+struct.pack("<I",binascii.crc32(header+payload))
        self.flash.erase_sector(slot)
        base=slot*NorFlash.SECTOR
        for offset in range(0,len(body),NorFlash.PAGE):
            self.flash.program(base+offset,body[offset:offset+NorFlash.PAGE])
        if self.flash.read(base,len(body))!=body:
            raise RuntimeError("Journal body readback failed")
        self.flash.program(base+511,b"\x00")
        return Record(slot,generation,payload)


if __name__=="__main__":
    journal=Journal(NorFlash())
    journal.append(b"previous")
    journal.append(b"latest")
    print(f"CH.2: recovered={journal.recover()}")
