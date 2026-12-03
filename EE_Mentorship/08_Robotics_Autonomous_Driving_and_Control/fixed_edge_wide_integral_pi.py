"""EE MENTORSHIP - BAI 283 - CD.2: INTEGER PI WITH WIDE INTEGRAL.

BUOC 1 - HOP CONG CU
  CC backward-Euler PI, normalized velocity input/output (16,15):
    kp_code=round(kp*4096), ki_dt_code=round(ki*dt*4096)
    product=coefficient_code*error_code  -> fraction=12+15=27
    I_candidate=I_old+ki_dt_code*error_code
    raw=kp_code*error_code+I_candidate
  Integral state signed32/F27; intermediates checked signed64. Compare
  raw voi command-code limits <<12 TRUOC rounding. Conditional anti-windup
  giong CC. Round output F27->F15 chi mot lan sau khi giu integral F27.
  kp=1,ki=50/s,dt=1ms -> kp_code=4096,ki_dt_code=205; effective ki=50.048828125/s.

BUOC 2 - BAI TOAN TU LAM
  Error=1 signal LSB, kp=0: neu round integral increment ve F15 moi tick
  thi 205/4096 rounds ve 0. Giu F27, 100 ticks se tich luy du output.

BUOC 3 - PHONG VE
  Gains duoc encode mot lan; reject coefficient clip/ki_dt rounded zero.
  step chi nhan signed16 integer; full-scale error subtraction phai lam
  wide va clamp truoc khi goi. Integral overflow raise truoc mutate state.
  limited flag bao ca anti-windup rejection va output clipping. Khong
  suy Schur linear proof CC cho quantized nonlinear loop. CPU/RAM O(1).

BUOC 4 - KIEM CHUNG VA GIT
  Test tiny-error accumulation, coefficient quantization, sign va clamp.
  Nguon: https://arm-software.github.io/CMSIS-DSP/main/group__PID.html
"""

from dataclasses import dataclass
from fixed_edge_signed_q_arithmetic import COEFFICIENT,checked,rescale,saturate,word_bounds
from loop_edge_backward_euler_pi import validate_gains


@dataclass(frozen=True)
class FixedStep:
    code: int
    limited: bool


class FixedPI:
    def __init__(self,kp=1.0,ki=50.0,dt=0.001):
        validate_gains(kp,ki,dt)
        p,i=COEFFICIENT.encode(kp),COEFFICIENT.encode(ki*dt)
        if p.clipped or i.clipped or i.code<=0:
            raise ValueError("Coefficients clipped or integral gain rounded to zero")
        self.kp_code,self.ki_dt_code=p.code,i.code
        self.integral=0

    def step(self,error_code):
        checked(error_code,16)
        increment=checked(self.ki_dt_code*error_code,32)
        proportional=checked(self.kp_code*error_code,32)
        candidate=checked(self.integral+increment,64)
        raw=checked(proportional+candidate,64)
        low,high=word_bounds(16)
        rejected=(raw>(high<<12) and error_code>0) or (raw<(low<<12) and error_code<0)
        if rejected:
            candidate=self.integral
            raw=checked(proportional+candidate,64)
        candidate=checked(candidate,32)
        output=saturate(rescale(raw,12),16)
        self.integral=candidate
        return FixedStep(output.code,rejected or output.clipped)


if __name__=="__main__":
    controller=FixedPI(kp=0)
    output=None
    for _ in range(100):
        output=controller.step(1)
    print(f"CD.2: tiny error after 100 ticks: integral={controller.integral} F27, output={output}")
