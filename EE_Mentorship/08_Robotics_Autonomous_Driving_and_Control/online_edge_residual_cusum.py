"""EE MENTORSHIP - BAI 276 - CB.3: TWO-SIDED RESIDUAL CUSUM.

BUOC 1 - HOP CONG CU
  Residual e=y_measured-y_predicted phai tinh TRUOC adaptive update.
  z=(e-baseline_mean)/sigma; reference k=0.5, threshold h=12:
    upper=max(0,upper+z-k); lower=max(0,lower-z-k)
    alarm = previous_alarm OR max(upper,lower)>=h
  sigma la residual scale tren baseline training, khong la standard error
  cua tham so RLS. update(e) tra alarm latched; reset ro rang khi tao object.

BUOC 2 - BAI TOAN TU LAM
  Tu tinh so mau de alarm voi z=+1, -1; thu z luan phien +/-0.4.
  So residual cua frozen baseline voi residual adaptive: adaptation co
  the che mat drift. Capstone dung frozen baseline de theo doi rieng.

BUOC 3 - PHONG VE
  NIST CUSUM cho process mean; residual ARX co the correlated. h/k nay la
  minh hoa, KHONG gan false-alarm probability hay detection guarantee.
  Gain/tau change khong nhat thiet tao mean shift tren moi excitation;
  alarm khong phan loai nguyen nhan. Khong auto reset hay dieu khien.
  Saturate sums tai h sau alarm de tranh overflow; CPU/RAM O(1).

BUOC 4 - KIEM CHUNG VA GIT
  Test hai dau, threshold tick, latch va invalid sample khong doi state.
  Nguon: https://itl.nist.gov/div898/software/dataplot/refman1/auxillar/cusum.htm
"""

import math


class ResidualCUSUM:
    def __init__(self, mean=0.0, sigma=4e-6, reference=0.5, threshold=12.0):
        if not all(math.isfinite(v) for v in (mean,sigma,reference,threshold)):
            raise ValueError("CUSUM parameters must be finite")
        if sigma<=0 or reference<=0 or threshold<=0:
            raise ValueError("CUSUM scale/reference/threshold must be positive")
        self.mean,self.sigma=mean,sigma
        self.reference,self.threshold=reference,threshold
        self.upper=self.lower=0.0
        self.alarm=False

    def update(self, residual):
        if not math.isfinite(residual):
            raise ValueError("Residual must be finite")
        z=(residual-self.mean)/self.sigma
        if not math.isfinite(z):
            raise ValueError("Normalized residual overflow")
        upper=min(self.threshold,max(0.0,self.upper+z-self.reference))
        lower=min(self.threshold,max(0.0,self.lower-z-self.reference))
        self.upper,self.lower=upper,lower
        self.alarm=self.alarm or max(upper,lower)>=self.threshold
        return self.alarm


if __name__=="__main__":
    detector=ResidualCUSUM(sigma=1,threshold=3)
    print(f"CB.3: alarms for z=1 repeated: {[detector.update(1) for _ in range(6)]}")
