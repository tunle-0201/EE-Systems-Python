"""EE MENTORSHIP - BAI 277 - CB.4: ONLINE ACTUATOR DRIFT CAPSTONE.

BUOC 1 - HOP CONG CU
  7000 PRBS transitions 1 ms, d=7 known from CA (not estimated here).
  Fit baseline on first 1500. At k=3500 true gain/tau changes from
  0.85/20 ms to 0.65/35 ms; sensor offset remains +0.0002 m/s.
  Reuse BZ exact ZOH lag with continuous velocity state across change.
  RLS starts k=1500, updates only with full-rank 256-sample window.
  First possible update k=1755; forgetting counts accepted updates,
  not elapsed wall time while the excitation gate is closed.
  Compare lambda=1 and 0.995, same theta0 and P0=100. Publish physical
  candidates only. Separate frozen baseline one-step residual CUSUM uses
  mean/RMS scale of TRAINING residuals, scale floor 4e-6 m/s.
  Freeze ALL models after k=6999. Test 1500 NEW sine transitions at final
  plant parameters; free-run seed once at y[7000], no test update/selection.

BUOC 2 - BAI TOAN TU LAM
  Ghep CB.1..3, compare held-out free-run error. Tai sao lambda=1 cham
  theo drift? Thu command constant: model phai duoc giu, P khong update.

BUOC 3 - PHONG VE
  Synthetic same-family verification, KHONG hardware identification hay
  adaptive controller. Fixed integer delay, low white measurement noise,
  no force/contact/saturation, thresholds chosen for this teaching setup.
  No held-out test used to tune parameters during run. Training residual
  scale is in-sample and not a calibrated false-alarm distribution.
  Gate O(W) per tick, dataset O(N); not a measured real-time budget.

BUOC 4 - KIEM CHUNG VA GIT
  Run demo and tests (batch identity, gates, CUSUM, drift/holdout isolation),
  update indexes and commit/push CB.4.
  Sources: https://www.mathworks.com/help/ident/ug/algorithms-for-online-estimation.html
  https://itl.nist.gov/div898/software/dataplot/refman1/auxillar/cusum.htm
"""

from dataclasses import dataclass
import math
import random
from ident_edge_prbs_excitation import PRBS7
from ident_edge_arx_least_squares import ARXModel,fit_arx
from ident_edge_delay_model_selection import free_run_rms
from latency_edge_velocity_lag import VelocityLag
from online_edge_recursive_least_squares import RecursiveLS
from online_edge_excitation_model_gate import ExcitationWindow,to_model
from online_edge_residual_cusum import ResidualCUSUM


def generate_stream(change=3500, noise=3e-6):
    if not isinstance(change,int) or not 1500<=change<7000 or not math.isfinite(noise) or noise<0:
        raise ValueError("Invalid stream parameters")
    prbs=PRBS7()
    commands=[prbs.next() for _ in range(7000)]
    commands += [0.004*math.sin(math.tau*4*k*0.001)+0.0015*math.sin(math.tau*17*k*0.001)
                 for k in range(1500)]
    plant=VelocityLag(initial_position=0,tau=0.020)
    rng=random.Random(277)
    observations=[0.0002+rng.gauss(0,noise)]
    for k in range(len(commands)):
        gain=0.85 if k<change else 0.65
        plant.tau=0.020 if k<change else 0.035
        plant.step(gain*(commands[k-7] if k>=7 else 0),0.001)
        observations.append(plant.velocity+0.0002+rng.gauss(0,noise))
    return commands,observations


@dataclass(frozen=True)
class Tracking:
    baseline: ARXModel
    full_history: ARXModel
    forgetting: ARXModel
    first_alarm: int | None
    updates: int


def track(commands, observations):
    """Consume transitions k<7000 only; trailing holdout is deliberately unread."""
    if len(commands)<7000 or len(observations)!=len(commands)+1:
        raise ValueError("Need 7000 transitions and matching observations")
    baseline=fit_arx(commands,observations,1500,7)
    residuals=[observations[k+1]-(baseline.a*observations[k]+baseline.b*commands[k-7]+baseline.c)
               for k in range(7,1500)]
    mean=sum(residuals)/len(residuals)
    sigma=max(4e-6,math.sqrt(sum((e-mean)**2 for e in residuals)/len(residuals)))
    detector=ResidualCUSUM(mean,sigma)
    theta=(baseline.a,baseline.b,baseline.c/0.01)
    estimators=[RecursiveLS(theta,forgetting=value) for value in (1.0,0.995)]
    accepted=[baseline,baseline]
    window=ExcitationWindow()
    first_alarm=None
    updates=0
    for k in range(1500,7000):
        phi=(observations[k]/0.01,commands[k-7]/0.01,1.0)
        target=observations[k+1]/0.01
        residual=observations[k+1]-(baseline.a*observations[k]+baseline.b*commands[k-7]+baseline.c)
        if detector.update(residual) and first_alarm is None:
            first_alarm=k
        window.append(phi)
        if not window.ready():
            continue
        for i,estimator in enumerate(estimators):
            estimator.update(phi,target)
            try:
                candidate=to_model(estimator.theta)
            except ValueError:
                continue
            accepted[i]=candidate
        updates+=1
    return Tracking(baseline,*accepted,first_alarm,updates)


def run():
    commands,observations=generate_stream()
    result=track(commands,observations)
    scores=tuple(free_run_rms(model,commands,observations,7000,8500)
                 for model in (result.baseline,result.full_history,result.forgetting))
    return result,scores


def demo():
    result,scores=run()
    assert result.first_alarm is not None and 3500<=result.first_alarm<3600
    assert abs(result.forgetting.gain-0.65)<0.01 and abs(result.forgetting.tau-0.035)<0.002
    assert scores[2]<scores[0]/10 and scores[2]<scores[1]/10
    print(f"CB.4: first alarm transition={result.first_alarm}, gated updates={result.updates}")
    print(f"CB.4: lambda=.995 gain={result.forgetting.gain:.6f}, tau={result.forgetting.tau*1000:.6f} ms")
    print("CB.4: held-out free-run RMS baseline/lambda=1/lambda=.995: "
          +" / ".join(f"{score:.8f}" for score in scores)+" m/s")


if __name__=="__main__":
    demo()
