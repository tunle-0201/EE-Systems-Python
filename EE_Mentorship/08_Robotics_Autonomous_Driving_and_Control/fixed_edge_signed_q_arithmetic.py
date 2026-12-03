"""EE MENTORSHIP - BAI 282 - CD.1: SIGNED FIXED-POINT ARITHMETIC.

BUOC 1 - HOP CONG CU
  Khai bao ro (word bits W, fraction bits F), khong dua vao ten Q mo ho:
    real_value = integer_code / 2^F
    signed range code = -2^(W-1) .. 2^(W-1)-1
  SIGNAL=(16,15): normalized velocity, 1 unit=0.01 m/s; +1 khong
  represent duoc, -1 represent chinh xac. COEFFICIENT=(16,12).
  round_ratio(n,d): nearest integer, ties AWAY FROM ZERO; Python round()
  dung ties-to-even nen khong thay the duoc. rescale(value,shift) dung
  integer division, KHONG dich phai so am voi rounding mac dinh.
  saturate(value,bits) tra code/flag; checked(value,bits) raise khi tran.

BUOC 2 - BAI TOAN TU LAM
  Tu tinh +/-0.5 LSB, +1, -1 cua SIGNAL; nhan hai codes thi F_product
  bang tong fraction bits. Vi sao wrap-around nguy hiem cho command?

BUOC 3 - PHONG VE
  Chi signed words 2..64 bits; Python integer khong tu wrap. Moi boundary
  word duoc mo phong bang checked/saturate; khong claim cycle count hay
  bit-exact voi thu vien CMSIS (rounding/algorithm co the khac).
  Encode float chi o bien I/O, dung as_integer_ratio de round minh bach.
  CPU/RAM O(1) voi gioi han word nay.

BUOC 4 - KIEM CHUNG VA GIT
  Test ties hai dau, full-scale asymmetry, overflow va rescaling; commit CD.1.
  Nguon: https://arm-software.github.io/CMSIS-DSP/main/group__PID.html
"""

from dataclasses import dataclass
import math


def word_bounds(bits):
    if type(bits) is not int or not 2<=bits<=64:
        raise ValueError("Signed word must have 2..64 bits")
    return -(1<<(bits-1)),(1<<(bits-1))-1


def checked(value,bits):
    low,high=word_bounds(bits)
    if type(value) is not int:
        raise ValueError("Integer code required")
    if not low<=value<=high:
        raise OverflowError("Signed arithmetic overflow")
    return value


@dataclass(frozen=True)
class Quantized:
    code: int
    clipped: bool


def saturate(value,bits):
    low,high=word_bounds(bits)
    if type(value) is not int:
        raise ValueError("Integer code required")
    return Quantized(max(low,min(high,value)),not low<=value<=high)


def round_ratio(numerator,denominator):
    if type(numerator) is not int or type(denominator) is not int or denominator<=0:
        raise ValueError("Need integer numerator and positive integer denominator")
    magnitude=(2*abs(numerator)+denominator)//(2*denominator)
    return -magnitude if numerator<0 else magnitude


def rescale(value,shift):
    checked(value,64)
    if type(shift) is not int or not 0<=shift<=62:
        raise ValueError("Right rescale shift must be 0..62")
    return round_ratio(value,1<<shift)


@dataclass(frozen=True)
class QFormat:
    bits: int
    fraction: int

    def __post_init__(self):
        word_bounds(self.bits)
        if type(self.fraction) is not int or not 0<=self.fraction<self.bits:
            raise ValueError("Fraction bits must be 0..bits-1")

    def encode(self,value):
        if not math.isfinite(value):
            raise ValueError("Finite value required")
        numerator,denominator=value.as_integer_ratio()
        return saturate(round_ratio(numerator<<self.fraction,denominator),self.bits)

    def decode(self,code):
        return checked(code,self.bits)/(1<<self.fraction)


SIGNAL=QFormat(16,15)
COEFFICIENT=QFormat(16,12)


if __name__=="__main__":
    print(f"CD.1: encode +1: {SIGNAL.encode(1.0)}, -1: {SIGNAL.encode(-1.0)}")
    print(f"CD.1: physical velocity LSB={0.01/(1<<15):.12g} m/s")
