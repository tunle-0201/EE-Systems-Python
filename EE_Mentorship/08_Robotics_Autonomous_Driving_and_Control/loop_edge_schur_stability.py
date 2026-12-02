"""EE MENTORSHIP - BAI 280 - CC.3: CLOSED-LOOP POLYNOMIAL & SCHUR TEST.

BUOC 1 - HOP CONG CU
  Unity negative feedback, G cua CC.1, backward Euler PI cua CC.2:
    1+G(z)*C(z)=0
    P(z)=z^d*(z-a)*(z-1)+b*((kp+ki*dt)*z-kp)
  characteristic() tra coefficients descending z powers, degree d+2.
  Schur recursion cho polynomial REAL monic q=[1,q1,...,qn]:
    reflection=qn
    q_reduced[i]=(q[i]-reflection*q[n-i])/(1-reflection^2), i=0..n-1
  Moi abs(reflection)<1 thi roots trong unit disk (exact arithmetic).
  schur() tra 'stable', 'unstable' hoac 'boundary' khi gan tolerance.

BUOC 2 - BAI TOAN TU LAM
  Tu nhan denominator de suy P, dac biet d=0 coefficients overlap.
  Lap polynomial tu roots da biet 0.2/0.7/1.1 de tu kiem chung recursion.

BUOC 3 - PHONG VE
  Float64 test khong la interval proof: abs(reflection) trong 1+/-tol
  tra boundary, KHONG chap nhan candidate. Fail numerical cung boundary.
  Degree<=34, d<=32 cho bai nay. Khong chi ra pole radius, phase margin
  hay robustness cho continuum model; kiem tra tung frozen linear model.
  CPU O(n^2), RAM O(n). Khong dung root solver phuc tap/dependency ngoai.

BUOC 4 - KIEM CHUNG VA GIT
  Test known roots, complex conjugate pairs, boundary va d=0; commit CC.3.
  Nguon: https://www.mathworks.com/help/dsp/ref/polynomialstabilitytest.html
  Schur recursion: https://www.eurasip.org/Proceedings/Eusipco/Eusipco2004/defevent/papers/cr1425.pdf
"""

from dataclasses import dataclass
import math
from loop_edge_backward_euler_pi import validate_gains


def characteristic(model,kp,ki):
    validate_gains(kp,ki,model.dt)
    if model.delay>32:
        raise ValueError("Delay above teaching polynomial limit")
    coefficients=[1.0,-(1+model.a),model.a]+[0.0]*model.delay
    coefficients[-2]+=model.b*(kp+ki*model.dt)
    coefficients[-1]-=model.b*kp
    if not all(math.isfinite(v) for v in coefficients):
        raise ValueError("Polynomial overflow")
    return tuple(coefficients)


@dataclass(frozen=True)
class SchurResult:
    status: str
    reflections: tuple[float,...]


def schur(coefficients,tolerance=1e-10):
    q=tuple(coefficients)
    if not 2<=len(q)<=35 or not all(math.isfinite(v) for v in q) or q[0]==0:
        raise ValueError("Need finite real polynomial degree 1..34 with nonzero leading term")
    if not math.isfinite(tolerance) or not 0<tolerance<=1e-3:
        raise ValueError("Tolerance must be in (0,0.001]")
    q=tuple(v/q[0] for v in q)
    reflections=[]
    while len(q)>1:
        if not all(math.isfinite(v) for v in q):
            return SchurResult("boundary",tuple(reflections))
        reflection=q[-1]
        reflections.append(reflection)
        if abs(reflection)>1+tolerance:
            return SchurResult("unstable",tuple(reflections))
        if abs(reflection)>=1-tolerance:
            return SchurResult("boundary",tuple(reflections))
        n=len(q)-1
        q=tuple((q[i]-reflection*q[n-i])/(1-reflection**2) for i in range(n))
    return SchurResult("stable",tuple(reflections))


if __name__=="__main__":
    print(f"CC.3: roots 0.2/0.7: {schur((1,-0.9,0.14))}")
    print(f"CC.3: root 1.1: {schur((1,-1.1))}")
