"""EE MENTORSHIP - BAI 275 - CB.2: EXCITATION & MODEL PUBLICATION GATE.

BUOC 1 - HOP CONG CU
  Cua so W scaled regressors phi=[y/0.01,u/0.01,1]: G=sum(phi*phi^T)/W.
  condition_inf=norm_inf(G)*norm_inf(inverse(G)); norm_inf=max row abs sum.
  Chi cho update RLS khi du W mau, G full rank va condition<=5000.
  Day la diagnostic tren cua so hien tai, khong chung minh persistent
  excitation cho moi thoi gian tuong lai. Constant command bi reject.
  to_model(theta,d,dt) doi c_scaled ve m/s, kiem tra pole/tau/gain/offset.

BUOC 2 - BAI TOAN TU LAM
  Thu phi constant, linear dependent va PRBS. Tai sao command range lon
  chua du de tach a/b/c? Tu tinh inverse 3x3 bang solve3 cua CA.

BUOC 3 - PHONG VE
  W=256, toi da 4096; bounds model la policy cho surrogate nay:
  tau 5..100 ms, gain 0.1..1.5, abs equilibrium offset<=0.002 m/s.
  Offset KHONG xac dinh duoc nguyen nhan sensor/actuator/disturbance.
  Gate khong sua estimator; caller giu model accepted cu khi reject va
  khong update P khi excitation thieu. Bounds khong bao dam stability
  cua closed loop. CPU O(W) moi tick; RAM O(W), demo offline 1 kHz.

BUOC 4 - KIEM CHUNG VA GIT
  Test rank failure, warmup/rollover, known inverse, physical bounds.
  Nguon: https://www.mathworks.com/help/ident/ug/algorithms-for-online-estimation.html
"""

from collections import deque
import math
from ident_edge_arx_least_squares import ARXModel,solve3


class ExcitationWindow:
    def __init__(self, size=256, max_condition=5000.0):
        if not isinstance(size,int) or not 4<=size<=4096:
            raise ValueError("Window size must be in 4..4096")
        if not math.isfinite(max_condition) or max_condition<1:
            raise ValueError("Invalid condition threshold")
        self.samples=deque(maxlen=size)
        self.max_condition=max_condition

    def append(self, features):
        phi=tuple(features)
        if len(phi)!=3 or not all(math.isfinite(v) and abs(v)<=10 for v in phi):
            raise ValueError("Scaled features must be finite and bounded")
        self.samples.append(phi)

    def condition(self):
        if len(self.samples)<self.samples.maxlen:
            return math.inf
        g=[[sum(phi[i]*phi[j] for phi in self.samples)/len(self.samples)
            for j in range(3)] for i in range(3)]
        try:
            columns=[solve3(g,[float(i==j) for i in range(3)]) for j in range(3)]
        except ValueError:
            return math.inf
        norm=max(sum(abs(v) for v in row) for row in g)
        inverse_norm=max(sum(abs(columns[j][i]) for j in range(3)) for i in range(3))
        return norm*inverse_norm

    def ready(self):
        return self.condition()<=self.max_condition


def to_model(theta, delay=7, dt=0.001):
    if len(theta)!=3:
        raise ValueError("Need three parameters")
    model=ARXModel(theta[0],theta[1],theta[2]*0.01,delay,dt)
    if not (0.005<=model.tau<=0.100 and 0.1<=model.gain<=1.5
            and abs(model.sensor_bias)<=0.002):
        raise ValueError("Candidate outside surrogate publication policy")
    return model


if __name__=="__main__":
    window=ExcitationWindow(size=4)
    for phi in ((1,0,1),(0,1,1),(-1,0,1),(0,-1,1)):
        window.append(phi)
    print(f"CB.2: condition_inf={window.condition():.1f}, ready={window.ready()}")
