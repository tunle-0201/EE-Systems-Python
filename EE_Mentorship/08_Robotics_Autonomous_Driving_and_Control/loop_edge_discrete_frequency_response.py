"""EE MENTORSHIP - BAI 278 - CC.1: ARX SMALL-SIGNAL FREQUENCY RESPONSE.

BUOC 1 - HOP CONG CU
  CA convention: y[k+1]=a*y[k]+b*u[k-d]+c. Tru equilibrium de bo c:
    G(z)=Y(z)/U(z)=b*z^(-(d+1))/(1-a*z^(-1))
    z=exp(j*2*pi*f*dt), 0<=f<=1/(2*dt)
  d la transport delay; d+1 trong numerator bao gom update y[k+1].
  actuator_response(model,hz) tra complex gain; abs() la amplitude ratio,
  cmath.phase() la phase wrapped radians, khong la phase margin.
  DC gain=b/(1-a); pure delay doi phase nhung khong doi magnitude.

BUOC 2 - BAI TOAN TU LAM
  Tu bien doi difference equation sang G. So d=0 va d=7 tai 10 Hz;
  dung sine vao plant, demodulate output sau khi transient da tat.

BUOC 3 - PHONG VE
  Chi small-signal linear model, khong saturation/variable delay. c khong
  anh huong G nhung offset chua bu van anh huong setpoint vat ly.
  Frequencies tren Nyquist bi reject de tranh nham alias. Khong suy ra
  closed-loop stability chi tu magnitude/phase tai vai diem. CPU/RAM O(1).

BUOC 4 - KIEM CHUNG VA GIT
  Test DC, delay phase, sine demodulation va invalid frequency; commit CC.1.
  Nguon: https://www.mathworks.com/help/ident/ref/dynamicsystem.freqresp.html
"""

import cmath
import math
from ident_edge_arx_least_squares import ARXModel


def actuator_response(model: ARXModel, hz: float) -> complex:
    if not math.isfinite(hz) or not 0<=hz<=0.5/model.dt:
        raise ValueError("Frequency must be between DC and Nyquist")
    inverse_z=cmath.exp(-1j*math.tau*hz*model.dt)
    return model.b*inverse_z**(model.delay+1)/(1-model.a*inverse_z)


if __name__=="__main__":
    a=math.exp(-0.001/0.02)
    model=ARXModel(a,0.85*(1-a),0,7,0.001)
    response=actuator_response(model,10)
    print(f"CC.1: 10 Hz magnitude={abs(response):.6f}, phase={math.degrees(cmath.phase(response)):.3f} deg")
