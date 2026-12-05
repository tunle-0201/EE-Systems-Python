"""EE MENTORSHIP - BAI 290 - CF.1: FIXED-LENGTH TELEMETRY & CRC-16.

BUOC 1 - HOP CONG CU
  Wire format 18 bytes, LITTLE endian, standard sizes/no native padding:
    offset 0: magic b'CF' (2); 2: version=1 (u8); 3: flags (u8)
    offset 4: sequence (u16); 6: acquisition timestamp_us (u32)
    offset 10: command code (i16, CD signal F15); 12: velocity_um_s (i32)
    offset 16: CRC (u16), covers first 16 bytes including header.
  flags bit0=lease expired, bits1..7 reserved/rejected. Velocity field
  la rounded physical velocity trong simulator, KHONG sensor ADC code.
  CRC poly=0x1021, init=0xffff, non-reflected, xorout=0; byte high bit first.
  crc16(b'123456789')=0x29b1. CRC wire byte order la little endian rieng.

BUOC 2 - BAI TOAN TU LAM
  Tu tinh frame size, pack timestamp 0x12345678, lat mot bit payload roi
  decode. Tai sao CRC-valid frame van co the la replay hay timestamp sai?

BUOC 3 - PHONG VE
  Validate exact length/version/reserved flags va integer bounds. CRC
  detect corruption, khong authentication va khong bao dam detect moi
  corruption. Khong cast struct native/padding. CPU/RAM O(1), fixed size.

BUOC 4 - KIEM CHUNG VA GIT
  Test known CRC vector, stdlib oracle, byte layout, bit flips va bounds.
  Sources: https://docs.python.org/3.11/library/struct.html
  https://docs.python.org/3.11/library/binascii.html#binascii.crc_hqx
"""

from dataclasses import dataclass
import struct
from fixed_edge_signed_q_arithmetic import checked
from runtime_edge_wrapping_microsecond_timer import uint32

MAGIC=b"CF"
VERSION=1
BODY=struct.Struct("<2sBBHIhi")
SIZE=BODY.size+2


def crc16(data):
    if not isinstance(data,(bytes,bytearray)):
        raise ValueError("CRC input must be bytes")
    crc=0xffff
    for byte in data:
        crc^=byte<<8
        for _ in range(8):
            crc=((crc<<1)^0x1021)&0xffff if crc&0x8000 else (crc<<1)&0xffff
    return crc


@dataclass(frozen=True)
class Frame:
    sequence: int
    timestamp_us: int
    command_code: int
    velocity_um_s: int
    flags: int=0

    def __post_init__(self):
        if type(self.sequence) is not int or not 0<=self.sequence<=65535:
            raise ValueError("Sequence must be uint16")
        if type(self.flags) is not int or not 0<=self.flags<=1:
            raise ValueError("Reserved flags must be zero")
        uint32(self.timestamp_us)
        checked(self.command_code,16)
        checked(self.velocity_um_s,32)

    def encode(self):
        body=BODY.pack(MAGIC,VERSION,self.flags,self.sequence,self.timestamp_us,
                       self.command_code,self.velocity_um_s)
        return body+struct.pack("<H",crc16(body))


def decode(data):
    if not isinstance(data,(bytes,bytearray)) or len(data)!=SIZE:
        raise ValueError("Need exactly 18 frame bytes")
    body=data[:-2]
    if crc16(body)!=struct.unpack("<H",data[-2:])[0]:
        raise ValueError("CRC mismatch")
    magic,version,flags,sequence,timestamp,command,velocity=BODY.unpack(body)
    if magic!=MAGIC or version!=VERSION:
        raise ValueError("Wrong magic or unsupported version")
    return Frame(sequence,timestamp,command,velocity,flags)


if __name__=="__main__":
    print(f"CF.1: frame size={SIZE}, CRC check={crc16(b'123456789'):04x}")
