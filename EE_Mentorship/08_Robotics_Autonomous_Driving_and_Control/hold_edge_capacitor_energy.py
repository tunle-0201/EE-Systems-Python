"""EE MENTORSHIP - BAI 302 - CI.1: CONSTANT-POWER HOLD-UP CAPACITOR.

BUOC 1 - HOP CONG CU
  C farads, V volts, output load P watts, converter efficiency eta:
    stored_energy=0.5*C*V^2
    usable_energy_to_floor=0.5*C*max(0,V^2-V_floor^2)
    V_new=sqrt(max(0,V_old^2-2*P*dt/(C*eta)))
  energy_to(floor) tra joules; consume(power,dt,efficiency) update voltage.
  Constant-power load rut current tang khi V giam. Hold-up time toi floor
  =usable_energy*eta/P, KHONG dung cong thuc constant-current C*dV/I.

BUOC 2 - BAI TOAN TU LAM
  C=10mF, V=3.3->2.7, P=0.5 W, eta=.9: tinh usable 18mJ va 32.4ms.
  Tai sao energy con duoi V_floor khong giup flash tiep tuc hoat dong?

BUOC 3 - PHONG VE
  Ideal C, constant eta/P, khong ESR/ESL, leakage, aging, DC bias hay
  converter dropout. Cong thuc load chi dang tin trong voltage range
  duoc gia dinh; sqrt clamp tai0 la numerical bound, khong load model
  sau converter shutdown. Validate bounds truoc mutate; CPU/RAM O(1).

BUOC 4 - KIEM CHUNG VA GIT
  Test energy identity, analytic floor time, substeps va invalid state.
  Source energy concept: https://www.ti.com/lit/ta/ssztbp1/ssztbp1.pdf
"""

import math


class HoldUpCapacitor:
    def __init__(self,capacitance,voltage=3.3):
        if not math.isfinite(capacitance) or not 1e-9<=capacitance<=10:
            raise ValueError("Capacitance must be 1e-9..10 F")
        if not math.isfinite(voltage) or not 0<=voltage<=100:
            raise ValueError("Voltage must be 0..100 V")
        self.capacitance,self.voltage=capacitance,voltage

    @property
    def energy(self):
        return 0.5*self.capacitance*self.voltage**2

    def energy_to(self,floor):
        if not math.isfinite(floor) or not 0<=floor<=100:
            raise ValueError("Floor must be 0..100 V")
        return 0.5*self.capacitance*max(0,self.voltage**2-floor**2)

    def consume(self,power,dt,efficiency=0.9):
        if not all(math.isfinite(v) for v in (power,dt,efficiency)):
            raise ValueError("Finite load parameters required")
        if not 0<=power<=1000 or not 0<dt<=10 or not 0<efficiency<=1:
            raise ValueError("Load/interval/efficiency out of range")
        square=self.voltage**2-2*power*dt/(self.capacitance*efficiency)
        self.voltage=math.sqrt(max(0,square))
        return self.voltage


if __name__=="__main__":
    cap=HoldUpCapacitor(0.010)
    print(f"CI.1: usable={cap.energy_to(2.7)*1000:.6f} mJ, hold-up={cap.energy_to(2.7)*0.9/0.5*1000:.6f} ms")
