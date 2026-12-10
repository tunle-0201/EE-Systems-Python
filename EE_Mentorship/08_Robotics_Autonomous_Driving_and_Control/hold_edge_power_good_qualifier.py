"""EE MENTORSHIP - BAI 303 - CI.2: HYSTERESIS & POWER-GOOD QUALIFICATION.

BUOC 1 - HOP CONG CU
  Configured teaching thresholds: rising=3.15 V, falling=2.7 V.
  Good=False: voltage>=rising LIEN TUC theo observed samples 200 us moi
  qualify True; sample trong deadband resets pending rise timer.
  Good=True: giu state trong deadband, voltage<=falling deassert NGAY.
  sample(voltage,now_us) dung uint32 elapsed CE, deassert-before-requalify.
  Day la qualification policy sampled; khong bien sample gap thanh bang
  chung voltage that luon tren threshold giua hai samples.

BUOC 2 - BAI TOAN TU LAM
  Sample 3.3 V tai0/100/200us: tick nao good? Dao 3.14/3.16 V khi chua
  good, roi khi da good. Tai sao khong nen debounce brownout deassert?

BUOC 3 - PHONG VE
  Policy KHONG copy datasheet supervisor nao. Hardware co threshold
  tolerance, propagation delay, POR validity va output electrical rules.
  Caller phai sample du deu; no independent comparator/watchdog. Giua
  sample khong duoc infer rail integrity. CPU/RAM O(1), time contract CE.

BUOC 4 - KIEM CHUNG VA GIT
  Test exact qualification, interrupted rise, hysteresis, wrap va bad clock.
  Source concepts: https://www.analog.com/en/resources/analog-dialogue/articles/voltage-supervisors-address-power-supply-noise-and-glitches.html
"""

import math
from runtime_edge_wrapping_microsecond_timer import elapsed,uint32


class PowerGood:
    def __init__(self,rising=3.15,falling=2.7,qualify_us=200):
        if not all(math.isfinite(v) for v in (rising,falling)) or not 0<falling<rising<=100:
            raise ValueError("Need 0<falling<rising<=100 V")
        if type(qualify_us) is not int or not 1<=qualify_us<=1_000_000:
            raise ValueError("Qualification must be 1..1000000 us")
        self.rising,self.falling,self.qualify_us=rising,falling,qualify_us
        self.good=False
        self.since=self.last=None

    def sample(self,voltage,now_us):
        if not math.isfinite(voltage) or not 0<=voltage<=100:
            raise ValueError("Voltage must be 0..100 V")
        uint32(now_us)
        if self.last is not None:
            elapsed(now_us,self.last)
        if voltage<=self.falling:
            self.good=False
            self.since=None
        elif not self.good:
            if voltage>=self.rising:
                if self.since is None:
                    self.since=now_us
                if elapsed(now_us,self.since)>=self.qualify_us:
                    self.good=True
            else:
                self.since=None
        self.last=now_us
        return self.good


if __name__=="__main__":
    monitor=PowerGood()
    print(f"CI.2: startup good={[monitor.sample(3.3,t) for t in (0,100,200)]}, brownout={monitor.sample(2.7,300)}")
