"""EE MENTORSHIP - BAI 307 - CJ.2: ESR DISCHARGE RK4 & ENERGY OBSERVER.

BUOC 1 - HOP CONG CU
  Ideal capacitor C noi tiep ESR, constant input power P:
    dVc/dt=-I(Vc,R,P)/C; dE_load/dt=P; dE_esr/dt=R*I^2
  Classical RK4 lay4 stage derivatives, update Vc va E_esr cung quadrature.
  energy_residual=E_initial-0.5*C*Vc^2-E_load-E_esr.
  Residual gan0 la numerical energy consistency, khong la measured accuracy.
  step(P,dt) validate4 stages VA endpoint truoc commit state; branch fold
  -> raise LoadCollapse va giu state cu. dt<=1ms, caller refine khi can.

BUOC 2 - BAI TOAN TU LAM
  R=0 so voi CI sqrt solution. R>0: cap energy mat bang load+ESR loss
  hay chi load? Giam timestep de kiem tra convergence/energy residual.

BUOC 3 - PHONG VE
  Fixed-step numerical model, khong guaranteed adaptive error bound hay
  exact brownout event localization. Khong continue constant-power model
  sau converter undervoltage; capstone stop khi terminal qua floor.
  Static ESR/load assumptions CJ.1 van bat buoc. CPU/RAM O(1) moi step.

BUOC 4 - KIEM CHUNG VA GIT
  Test no-ESR analytic limit, energy accounting va atomic stage failure.
  Source circuit assumptions: https://www.analog.com/en/resources/technical-articles/replace-batteries-in-power-ride-through-applications-with-robust-supercaps.html
"""

import math
from hold_edge_capacitor_energy import HoldUpCapacitor
from esr_edge_constant_power_operating_point import operating_point,LoadCollapse


class ESRDischarge:
    def __init__(self,capacitance,voltage=3.3,esr=1.0):
        cap=HoldUpCapacitor(capacitance,voltage)
        operating_point(voltage,esr,0)
        self.capacitance,self.voltage,self.esr=capacitance,voltage,esr
        self.initial_energy=cap.energy
        self.load_energy=self.esr_energy=0.0

    @property
    def energy_residual(self):
        return self.initial_energy-0.5*self.capacitance*self.voltage**2-self.load_energy-self.esr_energy

    def step(self,input_power,dt):
        if not math.isfinite(dt) or not 0<dt<=0.001:
            raise ValueError("Step must be in (0,0.001] s")
        def rate(voltage):
            if voltage<=0:
                raise LoadCollapse("RK stage depleted the capacitor")
            point=operating_point(voltage,self.esr,input_power)
            return -point.current/self.capacitance,point.loss
        v1,e1=rate(self.voltage)
        v2,e2=rate(self.voltage+v1*dt/2)
        v3,e3=rate(self.voltage+v2*dt/2)
        v4,e4=rate(self.voltage+v3*dt)
        voltage=self.voltage+dt*(v1+2*v2+2*v3+v4)/6
        if voltage<=0:
            raise LoadCollapse("RK endpoint depleted the capacitor")
        endpoint=operating_point(voltage,self.esr,input_power)
        self.voltage=voltage
        self.load_energy+=input_power*dt
        self.esr_energy+=dt*(e1+2*e2+2*e3+e4)/6
        return endpoint


if __name__=="__main__":
    cap=ESRDischarge(0.02)
    for _ in range(300):
        point=cap.step(0.5/0.9,0.0001)
    print(f"CJ.2: Vc={cap.voltage:.6f}, terminal={point.terminal:.6f} V, residual={cap.energy_residual:.3e} J")
