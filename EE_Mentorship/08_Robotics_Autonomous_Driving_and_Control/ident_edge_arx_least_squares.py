"""EE MENTORSHIP - BAI 271 - CA.2: FIRST-ORDER ARX + INTERCEPT OLS.

BUOC 1 - HOP CONG CU
  Mau u[k] la command giu trong interval k, y[k] la velocity do tai dau interval:
    y[k+1]=a*y[k]+b*u[k-d]+c
  d la TRANSPORT delay, nen u[0] anh huong som nhat den y[d+1]. Khong nham
  d voi nk cua thu vien ARX dung convention index khac.
  features=[y[k]/0.01,u[k-d]/0.01,1], target=y[k+1]/0.01.
  Normal equations (X^T*X)*theta=X^T*y, giai he 3x3 pivoting thu cong.
  fit_arx(u,y,end,delay,dt) chi doc transitions k<end; y phai dai len(u)+1.
  Sau fit: tau=-dt/log(a), gain=b/(1-a), sensor_bias=c/(1-a).
  ARXModel.free_run(u,initial_y,start,end) dung y du doan cua CHINH NO.

BUOC 2 - BAI TOAN TU LAM
  Tu tao dataset khong noise voi tau=20 ms va gain=0.85, fit a/b/c. Tai sao
  command constant khong du tach b va intercept c? Thu d sai.

BUOC 3 - PHONG VE
  Chi nhan stable positive first-order plant: 0<a<1, b>0. Fit co the bi
  bias do noise ca o regressor y (errors-in-variables). Scaling giam mat
  can bang so, KHONG sua moi ill-conditioning cua normal equations.
  Rank-thieu reject; khong dung pseudo-inverse hay regularization ngam.
  c/(1-a) la equilibrium offset; chi goi sensor_bias khi khong co nguon
  DC disturbance/actuator offset khac nhu gia dinh cua experiment CA.4.
  CPU O(N), RAM O(1) luc fit; free-run tra list O(prediction length).

BUOC 4 - KIEM CHUNG VA GIT
  Chay tests exact fit, rank va indexing; commit/push CA.2.
  Nguon: https://www.mathworks.com/help/ident/ref/arx.html
"""

from dataclasses import dataclass
import math


def solve3(matrix,rhs):
    if len(matrix)!=3 or any(len(row)!=3 for row in matrix) or len(rhs)!=3:
        raise ValueError("Can he 3x3")
    if not all(math.isfinite(v) for row in matrix for v in row) or not all(math.isfinite(v) for v in rhs):
        raise ValueError("Matrix phai huu han")
    augmented=[list(row)+[value] for row,value in zip(matrix,rhs)]
    scale=max(abs(v) for row in matrix for v in row)
    for column in range(3):
        pivot=max(range(column,3),key=lambda row:abs(augmented[row][column]))
        if abs(augmented[pivot][column])<=max(1.0,scale)*1e-10:
            raise ValueError("Regression rank-deficient/ill-conditioned")
        augmented[column],augmented[pivot]=augmented[pivot],augmented[column]
        divisor=augmented[column][column]
        augmented[column]=[v/divisor for v in augmented[column]]
        for row in range(3):
            if row!=column:
                factor=augmented[row][column]
                augmented[row]=[a-factor*b for a,b in zip(augmented[row],augmented[column])]
    return tuple(row[3] for row in augmented)


@dataclass(frozen=True)
class ARXModel:
    a: float
    b: float
    c: float
    delay: int
    dt: float

    def __post_init__(self):
        if not all(math.isfinite(v) for v in (self.a,self.b,self.c,self.dt)) or not 0<self.a<1 or self.b<=0 or self.dt<=0:
            raise ValueError("Can stable positive first-order ARX")
        if not isinstance(self.delay,int) or self.delay<0:
            raise ValueError("Delay phai nguyen khong am")

    @property
    def tau(self):
        return -self.dt/math.log(self.a)

    @property
    def gain(self):
        return self.b/(1-self.a)

    @property
    def sensor_bias(self):
        return self.c/(1-self.a)

    def free_run(self,commands,initial_y,start,end):
        if not isinstance(start,int) or not isinstance(end,int) or not 0<=start<end<=len(commands) or not math.isfinite(initial_y):
            raise ValueError("Free-run bounds/state khong hop le")
        state=initial_y
        predictions=[]
        for k in range(start,end):
            command=commands[k-self.delay] if k>=self.delay else 0.0
            if not math.isfinite(command):
                raise ValueError("Command phai huu han")
            state=self.a*state+self.b*command+self.c
            if not math.isfinite(state):
                raise ValueError("Prediction tran")
            predictions.append(state)
        return predictions


def fit_arx(commands,observations,end,delay,dt=0.001):
    if len(observations)!=len(commands)+1 or not isinstance(end,int) or not 10<=end<=len(commands):
        raise ValueError("Dataset lengths/training end khong hop le")
    if not isinstance(delay,int) or not 0<=delay<end-3:
        raise ValueError("Delay khong hop le")
    matrix=[[0.0]*3 for _ in range(3)]
    rhs=[0.0]*3
    for k in range(delay,end):
        features=(observations[k]/0.01,commands[k-delay]/0.01,1.0)
        target=observations[k+1]/0.01
        if not all(math.isfinite(v) for v in (*features,target)):
            raise ValueError("Training data phai huu han")
        for i in range(3):
            rhs[i]+=features[i]*target
            for j in range(3):
                matrix[i][j]+=features[i]*features[j]
    a,b,c_scaled=solve3(matrix,rhs)
    return ARXModel(a,b,c_scaled*0.01,delay,dt)


if __name__=="__main__":
    a=math.exp(-0.001/0.02)
    model=ARXModel(a,0.85*(1-a),0.0002*(1-a),7,0.001)
    print(f"CA.2: tau={model.tau:.6f} s, gain={model.gain:.6f}, bias={model.sensor_bias:.8f} m/s")
