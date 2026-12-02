"""EE MENTORSHIP - BAI 279 - CC.2: SAMPLED PI WITH EXPLICIT TIMING.

BUOC 1 - HOP CONG CU
  Tick k: doc y[k], e[k]=r[k]-y[k], update integral ROI tinh u[k]:
    I_candidate=I_previous+ki*dt*e[k]
    u_raw=kp*e[k]+I_candidate
    C(z)=kp+ki*dt/(1-z^(-1))       (backward Euler, khi KHONG clamp)
  kp dimensionless, ki 1/s voi input/output velocity m/s; dt seconds.
  SampledPI.step(error) conditional anti-windup: bo integral increment
  neu u_raw vuot limit va error day xa hon vao saturation, roi clamp u.
  limit=None danh cho phan tich linear offline; mac dinh limit=0.01 m/s.
  pi_response() chi danh cho linear C, reject DC vi integrator pole z=1.

BUOC 2 - BAI TOAN TU LAM
  Viet lai recurrence incremental u[k]-u[k-1] khi khong saturation.
  Thu error constant, dao dau error va quan sat integral recovery.

BUOC 3 - PHONG VE
  kp>=0, ki>0, 0<dt<=10 ms; validate truoc mutate state. Clamp thay doi
  dynamics: Schur test CC.3 chi chung minh cho vong linear khong clamp.
  Sensor offset can duoc bu truoc loop neu muon velocity vat ly chinh xac.
  Khong auto-reset, khong auto-tune gain; CPU/RAM O(1).

BUOC 4 - KIEM CHUNG VA GIT
  Test backward-Euler timing, saturation, unwind, invalid state; commit CC.2.
  Nguon: https://www.mathworks.com/help/control/ug/discrete-time-proportional-integral-derivative-pid-controller.html
"""

import cmath
import math


def validate_gains(kp,ki,dt):
    if not all(math.isfinite(v) for v in (kp,ki,dt)) or kp<0 or ki<=0 or not 0<dt<=0.01:
        raise ValueError("Need kp>=0, ki>0 and dt in (0,0.01]")


def pi_response(kp,ki,dt,hz):
    validate_gains(kp,ki,dt)
    if not math.isfinite(hz) or not 0<hz<=0.5/dt:
        raise ValueError("PI frequency must be above DC and below Nyquist")
    return kp+ki*dt/(1-cmath.exp(-1j*math.tau*hz*dt))


class SampledPI:
    def __init__(self,kp,ki,dt=0.001,limit=0.01):
        validate_gains(kp,ki,dt)
        if limit is not None and (not math.isfinite(limit) or limit<=0):
            raise ValueError("Limit must be positive, finite or None")
        self.kp,self.ki,self.dt,self.limit=kp,ki,dt,limit
        self.integral=0.0

    def step(self,error):
        if not math.isfinite(error):
            raise ValueError("Error must be finite")
        integral=self.integral+self.ki*self.dt*error
        raw=self.kp*error+integral
        if not math.isfinite(integral) or not math.isfinite(raw):
            raise ValueError("PI overflow")
        if self.limit is not None:
            if (raw>self.limit and error>0) or (raw<-self.limit and error<0):
                integral=self.integral
                raw=self.kp*error+integral
            raw=max(-self.limit,min(self.limit,raw))
        self.integral=integral
        return raw


if __name__=="__main__":
    controller=SampledPI(0.5,30)
    print(f"CC.2: outputs for error=0.001 m/s: {[controller.step(0.001) for _ in range(3)]}")
