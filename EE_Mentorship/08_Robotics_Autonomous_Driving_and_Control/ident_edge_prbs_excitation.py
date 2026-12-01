"""EE MENTORSHIP - BAI 270 - CA.1: BOUNDED PRBS EXCITATION.

BUOC 1 - HOP CONG CU
  Thanh ghi LFSR 7-bit, state khac 0, feedback=bit6 XOR bit5, dich trai
  va chen feedback vao bit0. Output bit6 cho +/-amplitude (m/s).
  PRBS7.next() giu moi bit hold_samples=8 calls; chu ky 127 bits, 1016 mau.
  Default amplitude=0.006 m/s. Nhieu lan doi chieu kich thich dynamics tot
  hon mot lenh constant; khong tu suy persistent excitation cho moi model order.

BUOC 2 - BAI TOAN TU LAM
  Tu lap LFSR va dem 127 state truoc khi lap lai. Doi hold_samples de thay
  thoi gian giu command; tai sao sample rate 1 kHz khong nghia excitation 1 kHz?

BUOC 3 - PHONG VE
  Chi tao waveform offline, KHONG gui den motor that. Bound amplitude
  khong la bao dam torque/travel/force an toan; experiment hardware can
  constraints va workflow rieng. Reject seed=0 (LFSR lockup). CPU/RAM O(1).

BUOC 4 - KIEM CHUNG VA GIT
  Chay demo/test period, bounds va reproducibility; commit/push CA.1.
  Nguon excitation: https://www.mathworks.com/help/slcontrol/ug/prbs-input-signals.html
"""

import math


class PRBS7:
    def __init__(self,seed: int=0x5D,amplitude: float=0.006,hold_samples: int=8):
        if not isinstance(seed,int) or not 1<=seed<=127:
            raise ValueError("Seed phai trong 1..127")
        if not math.isfinite(amplitude) or not 0<amplitude<=0.01:
            raise ValueError("Amplitude phai trong (0,0.01] m/s")
        if not isinstance(hold_samples,int) or hold_samples<1:
            raise ValueError("hold_samples phai nguyen duong")
        self.state,self.amplitude,self.hold_samples=seed,amplitude,hold_samples
        self.remaining=0
        self.value=0.0

    def next(self) -> float:
        if self.remaining==0:
            bit=(self.state>>6)&1
            self.value=self.amplitude if bit else -self.amplitude
            feedback=((self.state>>6)^(self.state>>5))&1
            self.state=((self.state<<1)&0x7F)|feedback
            self.remaining=self.hold_samples
        self.remaining-=1
        return self.value


if __name__=="__main__":
    signal=PRBS7()
    values=[signal.next() for _ in range(1016)]
    print(f"CA.1: period=1016 samples, bounds={min(values):+.6f}..{max(values):+.6f} m/s")
