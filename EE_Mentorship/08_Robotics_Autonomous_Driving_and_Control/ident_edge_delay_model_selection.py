"""EE MENTORSHIP - BAI 272 - CA.3: DELAY SEARCH ON VALIDATION DATA.

BUOC 1 - HOP CONG CU
  Chia chronologically: training transitions [0,train_end), validation
  [train_end,validation_end), test [validation_end,N). Khong shuffle time series.
  select_delay(u,y,train_end,validation_end,candidates) fit a/b/c RIENG tren
  training cho moi d, reject model ngoai mien vat ly, free-run validation.
  Moi validation run chi seed y[train_end] mot lan; cac y sau la model output.
  score=RMS(y_hat[k+1]-y_measured[k+1]), don vi m/s. Chon d score nho nhat.
  Selection giu model, validation_rms, scores cua cac candidate hop le.

BUOC 2 - BAI TOAN TU LAM
  Tu so d=0..12; xem sai score khi d lech mot sample. Tai sao one-step
  prediction voi measured y moi tick khong tuong duong free-run validation?

BUOC 3 - PHONG VE
  Validation duoc dung de CHON d nen khong con la unbiased final test.
  Khong refit tren validation trong bai nay; capstone giu test rieng. Chi
  tim integer delay va first-order structure, khong fraction delay, colored
  noise, nonlinear friction hay closed-loop identification. CPU O(N*candidates).

BUOC 4 - KIEM CHUNG VA GIT
  Chay tests delay search va test-data isolation; commit/push CA.3.
  Nguon: https://www.mathworks.com/help/ident/ug/preliminary-step-estimating-model-orders-and-input-delays.html
"""

from dataclasses import dataclass
import math
from ident_edge_arx_least_squares import ARXModel,fit_arx


def free_run_rms(model: ARXModel,commands,observations,start,end):
    if (len(observations)!=len(commands)+1 or not isinstance(start,int)
            or not isinstance(end,int) or not 0<=start<end<=len(commands)):
        raise ValueError("Observation lengths/scoring bounds khong hop le")
    predictions=model.free_run(commands,observations[start],start,end)
    truth=observations[start+1:end+1]
    if not all(math.isfinite(v) for v in truth):
        raise ValueError("Scoring outputs phai huu han")
    return math.sqrt(sum((p-y)**2 for p,y in zip(predictions,truth))/len(predictions))


@dataclass(frozen=True)
class Selection:
    model: ARXModel
    validation_rms: float
    scores: tuple[tuple[int,float],...]


def select_delay(commands,observations,train_end,validation_end,candidates=range(13),dt=0.001):
    if len(observations)!=len(commands)+1 or not isinstance(train_end,int) or not isinstance(validation_end,int) or not 10<=train_end<validation_end<=len(commands):
        raise ValueError("Training/validation split khong hop le")
    delays=tuple(candidates)
    if not delays or any(not isinstance(d,int) or not 0<=d<train_end-3 for d in delays):
        raise ValueError("Delay candidates khong hop le")
    if not math.isfinite(dt) or dt<=0:
        raise ValueError("dt phai duong")
    scores=[]
    best=None
    for delay in delays:
        try:
            model=fit_arx(commands,observations,train_end,delay,dt)
        except ValueError:
            continue
        score=free_run_rms(model,commands,observations,train_end,validation_end)
        scores.append((delay,score))
        if best is None or score<best[0]:
            best=(score,model)
    if best is None:
        raise ValueError("Khong co model stable/positive va du excitation")
    return Selection(best[1],best[0],tuple(scores))


if __name__=="__main__":
    print("CA.3: fit on training, choose delay on free-run validation, reserve test outputs")
