"""EE MENTORSHIP - BAI 266 - BZ.2: FIRST-ORDER VELOCITY SERVO LAG.

BUOC 1 - HOP CONG CU
  Actuator velocity: tau*dv/dt+v=command, tau=20 ms. Giu command trong dt:
    v_new=command+(v_old-command)*exp(-dt/tau)
    x_new=x_old+command*dt+(v_old-command)*tau*(1-exp(-dt/tau))
  VelocityLag(initial_position,tau).step(command,dt) tich phan CHINH XAC
  cho model ZOH nay, khong dung x+=v_new*dt. Limit command +/-0.01 m/s.
  Gui command=0 khong lam actual velocity bang 0 tuc thoi.

BUOC 2 - BAI TOAN TU LAM
  Bat dau v=0.01 m/s, gui zero: tu tinh quang duong duoi e^-t/tau den
  vo cung la v0*tau=0.0002 m. Tai sao force van co the tang khi stop?

BUOC 3 - PHONG VE
  Day la closed-loop actuator surrogate, khong motor inertia/force balance;
  reaction wall khong tac dong truc tiep vao v, chi qua force controller.
  Khong FOC, saturation torque hay STO. dt<=10 ms; CPU/RAM O(1).

BUOC 4 - KIEM CHUNG VA GIT
  Chay demo/test analytic position va stop tail; commit/push BZ.2.
  Nguon ZOH: https://www.mathworks.com/help/control/ug/continuous-discrete-conversion-methods.html
"""

import math


class VelocityLag:
    def __init__(self,initial_position: float=0.015,tau: float=0.020):
        if not all(math.isfinite(v) for v in (initial_position,tau)) or tau<=0:
            raise ValueError("Actuator x/tau khong hop le")
        self.position,self.tau=initial_position,tau
        self.velocity=0.0

    def step(self,command: float,dt: float):
        if not all(math.isfinite(v) for v in (command,dt,self.position,self.velocity)) or not 0<dt<=0.01 or abs(command)>0.01+1e-12:
            raise ValueError("Actuator command/dt khong hop le")
        decay=math.exp(-dt/self.tau)
        velocity=command+(self.velocity-command)*decay
        position=self.position+command*dt+(self.velocity-command)*self.tau*(-math.expm1(-dt/self.tau))
        if not all(math.isfinite(v) for v in (position,velocity)):
            raise ValueError("Actuator state tran")
        self.position,self.velocity=position,velocity


if __name__=="__main__":
    axis=VelocityLag(0)
    axis.velocity=0.01
    for _ in range(1000):
        axis.step(0,0.001)
    print(f"BZ.2: zero command stop-tail distance={axis.position:.8f} m")
