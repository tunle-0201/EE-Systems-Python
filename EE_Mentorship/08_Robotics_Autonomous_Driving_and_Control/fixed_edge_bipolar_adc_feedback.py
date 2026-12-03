"""EE MENTORSHIP - BAI 284 - CD.3: BIPOLAR ADC & ZERO-CODE CALIBRATION.

BUOC 1 - HOP CONG CU
  Ideal offset-binary teaching ADC, bits=N, velocity range [-FS,+FS):
    LSB=2*FS/2^N; midpoint=2^(N-1)
    code=clamp(midpoint+nearest_away((velocity+bias)/LSB),0,2^N-1)
  zero_code la code do khi velocity THUC bang 0 (khong phai tu dong biet
  bias). decode(code,zero_code)=(code-zero_code)*LSB.
  bits=12,FS=0.012 m/s -> LSB=5.859375e-6 m/s, lon hon SIGNAL LSB.
  encode_error(reference,measured) encode normalized velocity /0.01,
  tru codes trong signed32 ROI clamp signed16; tra clipping diagnostics.

BUOC 2 - BAI TOAN TU LAM
  Tinh zero_code voi bias=0.0002 m/s. Thu +/-FS va setpoint reversal:
  +32767-(-32768)=65535, KHONG duoc tru bang signed16 wrap-around.

BUOC 3 - PHONG VE
  Model round-mid-tread duoc khai bao ro, khong thay datasheet transfer
  function cua ADC that. Quantization error <=half LSB chi khi KHONG clip.
  One-sample zero calibration chi vi simulation noiseless; hardware can
  average, noise/drift/gain/INL/DNL analysis. ADC clipping flag phai duoc
  caller xu ly, khong tu suy ra safe command. CPU/RAM O(1).

BUOC 4 - KIEM CHUNG VA GIT
  Test zero calibration, LSB, clipping, wide subtraction va invalid codes.
  Nguon: https://wiki.analog.com/university/courses/electronics/text/chapter-20
"""

from dataclasses import dataclass
import math
from fixed_edge_signed_q_arithmetic import SIGNAL,checked,round_ratio,saturate


@dataclass(frozen=True)
class ADCReading:
    code: int
    clipped: bool


class BipolarADC:
    def __init__(self,bits=12,full_scale=0.012):
        if type(bits) is not int or not 2<=bits<=24 or not math.isfinite(full_scale) or full_scale<=0:
            raise ValueError("Need 2..24 bits and positive finite full scale")
        self.bits=bits
        self.midpoint=1<<(bits-1)
        self.maximum=(1<<bits)-1
        self.lsb=2*full_scale/(1<<bits)
        if not math.isfinite(self.lsb) or self.lsb<=0:
            raise ValueError("Invalid ADC LSB")

    def read(self,velocity,bias=0.0):
        if not all(math.isfinite(v) for v in (velocity,bias)):
            raise ValueError("Finite velocity and bias required")
        scaled=(velocity+bias)/self.lsb
        if not math.isfinite(scaled):
            raise ValueError("ADC scaling overflow")
        numerator,denominator=scaled.as_integer_ratio()
        raw=self.midpoint+round_ratio(numerator,denominator)
        return ADCReading(max(0,min(self.maximum,raw)),not 0<=raw<=self.maximum)

    def decode(self,code,zero_code):
        if any(type(v) is not int or not 0<=v<=self.maximum for v in (code,zero_code)):
            raise ValueError("ADC codes outside unsigned word")
        return (code-zero_code)*self.lsb


@dataclass(frozen=True)
class EncodedError:
    code: int
    signal_clipped: bool
    difference_clipped: bool


def encode_error(reference,measured):
    ref=SIGNAL.encode(reference/0.01)
    obs=SIGNAL.encode(measured/0.01)
    difference=saturate(checked(ref.code-obs.code,32),16)
    return EncodedError(difference.code,ref.clipped or obs.clipped,difference.clipped)


if __name__=="__main__":
    adc=BipolarADC()
    zero=adc.read(0,bias=0.0002)
    print(f"CD.3: LSB={adc.lsb:.12g} m/s, calibrated zero code={zero.code}")
