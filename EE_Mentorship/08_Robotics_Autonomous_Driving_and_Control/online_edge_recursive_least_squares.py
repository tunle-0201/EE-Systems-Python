"""EE MENTORSHIP - BAI 274 - CB.1: RECURSIVE LEAST SQUARES (RLS).

BUOC 1 - HOP CONG CU
  Giu convention CA: y[k+1]=a*y[k]+b*u[k-d]+c, delay d da biet.
  phi=[y[k]/0.01,u[k-d]/0.01,1], target=y[k+1]/0.01.
  theta=[a,b,c/0.01]. Moi mau chi can 3 tham so va matrix P 3x3:
    q=P*phi; denominator=lambda+phi^T*q; K=q/denominator
    error=target-phi^T*theta                 (TRUOC update)
    theta_new=theta+K*error
    P_new=(P-q*q^T/denominator)/lambda
  lambda trong [0.95,1]: 1 giu lich su; <1 giam trong so mau cu.
  p0*I la inverse-information prior, khong phai confidence interval.
  update(phi,target) tra pre-update residual theo don vi scaled.

BUOC 2 - BAI TOAN TU LAM
  Viet update tu cong thuc; dung lambda=1 va so voi batch ridge LS:
    (I/p0+sum(phi*phi^T))*theta=sum(phi*target)+theta0/p0.
  Sau do doi gain giua stream de quan sat trade-off noise/tracking.

BUOC 3 - PHONG VE
  Khong du excitation thi P co the tang khi forgetting: caller phai gate.
  Kiem tra finite va positive definiteness truoc commit state. Float64,
  symmetrize P, reject neu Cholesky fail; khong square-root RLS production.
  Noise trong y-regressor van gay errors-in-variables bias. Khong auto
  apply model vao controller. CPU/RAM O(1), 3x3, khong luu dataset.

BUOC 4 - KIEM CHUNG VA GIT
  Test batch ridge equivalence, forgetting, atomic rejection; commit CB.1.
  Nguon: https://www.mathworks.com/help/ident/ug/algorithms-for-online-estimation.html
"""

import math


def positive_definite(matrix):
    """Small Cholesky diagnostic; raises before estimator state is changed."""
    lower=[[0.0]*3 for _ in range(3)]
    for i in range(3):
        for j in range(i+1):
            value=matrix[i][j]-sum(lower[i][k]*lower[j][k] for k in range(j))
            if not math.isfinite(value) or (i==j and value<=0):
                raise ValueError("P lost positive definiteness")
            lower[i][j]=math.sqrt(value) if i==j else value/lower[j][j]


class RecursiveLS:
    def __init__(self, theta=(0.9,0.05,0.0), forgetting=0.995, p0=100.0):
        theta=tuple(theta)
        if len(theta)!=3 or not all(math.isfinite(v) for v in theta):
            raise ValueError("Need three finite parameters")
        if not math.isfinite(forgetting) or not 0.95<=forgetting<=1:
            raise ValueError("Forgetting must be in [0.95,1]")
        if not math.isfinite(p0) or not 0<p0<=1e6:
            raise ValueError("p0 must be positive and bounded")
        self.theta=theta
        self.forgetting=forgetting
        self.p=tuple(tuple(p0 if i==j else 0.0 for j in range(3)) for i in range(3))

    def update(self, features, target):
        phi=tuple(features)
        if len(phi)!=3 or not all(math.isfinite(v) for v in (*phi,target)):
            raise ValueError("Need three finite features and finite target")
        q=[sum(self.p[i][j]*phi[j] for j in range(3)) for i in range(3)]
        denominator=self.forgetting+sum(phi[i]*q[i] for i in range(3))
        if not math.isfinite(denominator) or denominator<=0:
            raise ValueError("Invalid RLS denominator")
        error=target-sum(phi[i]*self.theta[i] for i in range(3))
        theta=tuple(self.theta[i]+q[i]*error/denominator for i in range(3))
        p=tuple(tuple((self.p[i][j]-q[i]*q[j]/denominator)/self.forgetting
                      for j in range(3)) for i in range(3))
        p=tuple(tuple((p[i][j]+p[j][i])/2 for j in range(3)) for i in range(3))
        if not all(math.isfinite(v) for v in theta):
            raise ValueError("RLS parameter overflow")
        positive_definite(p)
        self.theta,self.p=theta,p
        return error


if __name__=="__main__":
    estimator=RecursiveLS()
    residual=estimator.update((0.2,0.6,1),0.23)
    print(f"CB.1: pre-update scaled residual={residual:.6f}, theta={estimator.theta}")
