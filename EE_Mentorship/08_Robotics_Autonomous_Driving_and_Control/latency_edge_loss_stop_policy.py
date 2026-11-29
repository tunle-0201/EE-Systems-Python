"""EE MENTORSHIP - BAI 268 - BZ.4: COMMAND SLEW & STALE-DATA STOP.

BUOC 1 - HOP CONG CU
  LossStopPolicy(started_at=0,max_age=80 ms).step(now,last_acquired,request)
  tra command velocity. Co fresh acquisition: regulate; qua max_age (hoac
  startup khong du lieu) -> TIMEOUT chot, khong tu rearm khi data quay lai.
  Gioi han |command|<=0.01 m/s, |delta_command|<=0.2*dt m/s.
  Sau fault, target command=0 NHUNG van di qua slew limiter. regulation_enabled
  False KHONG dong nghia actuator da dung, cung khong la hardware disable.
  Deadline kiem tra tu acquisition DA CHAP NHAN truoc khi nhan timestamp moi;
  frame den dung deadline khong duoc xoa khoang thoi gian da qua han.

BUOC 2 - BAI TOAN TU LAM
  Dang command=0.01, fault timeout: thoi gian toi thieu de command ve 0 la
  0.01/0.2=50 ms. Cong them lag BZ.2, tinh vi sao van con travel.

BUOC 3 - PHONG VE
  Day la controlled command ramp, khong STO, emergency stop, brake hoac
  force-safe guarantee. Force co the tang trong stop-tail. Caller phai goi
  deu; dt>3 ms/clock sai thi reject truoc mutate, chua watchdog doc lap.
  Timestamp future/nonfinite reject; sample value freeze nhung timestamp
  van moi can diagnostic khac. CPU/RAM O(1).

BUOC 4 - KIEM CHUNG VA GIT
  Chay demo/test exact deadline, latch va slew; commit/push BZ.4.
  Nguon timeout concept: https://control.ros.org/master/doc/ros2_controllers/joint_trajectory_controller/doc/parameters.html
"""

import math


class LossStopPolicy:
    def __init__(self,started_at: float=0,max_age: float=0.080):
        if not all(math.isfinite(v) for v in (started_at,max_age)) or max_age<=0:
            raise ValueError("Policy time parameters khong hop le")
        self.started_at,self.max_age=started_at,max_age
        self.last_tick=None
        self.accepted_acquired=None
        self.velocity=0.0
        self.fault=None
        self.regulation_enabled=False

    def step(self,now: float,last_acquired: float | None,request: float) -> float:
        if not all(math.isfinite(v) for v in (now,request)) or now<self.started_at:
            raise ValueError("Policy clock/request khong hop le")
        dt=0.001 if self.last_tick is None else now-self.last_tick
        if not 0<dt<=0.003+1e-12:
            raise ValueError("Policy caller phai tick deu, clock tang")
        if last_acquired is not None and (not math.isfinite(last_acquired) or last_acquired>now or last_acquired<self.started_at):
            raise ValueError("Acquisition clock khong hop le")
        if last_acquired is not None and self.accepted_acquired is not None and last_acquired<self.accepted_acquired:
            raise ValueError("Acquisition clock khong duoc quay lui")
        reference=self.started_at if self.accepted_acquired is None else self.accepted_acquired
        if self.fault is None and now-reference>=self.max_age-1e-12:
            self.fault="TIMEOUT"
        if self.fault is None and last_acquired is not None:
            self.accepted_acquired=last_acquired
        self.regulation_enabled=self.fault is None and last_acquired is not None
        target=max(-0.01,min(0.01,request)) if self.regulation_enabled else 0.0
        self.velocity+=max(-0.2*dt,min(0.2*dt,target-self.velocity))
        self.last_tick=now
        return self.velocity


if __name__=="__main__":
    policy=LossStopPolicy()
    for k in range(50):
        policy.step(k/1000,k/1000,0.01)
    for k in range(50,130):
        policy.step(k/1000,0.049,0.01)
    print(f"BZ.4: fault={policy.fault}, command at deadline={policy.velocity:.8f} m/s (not zero yet)")
