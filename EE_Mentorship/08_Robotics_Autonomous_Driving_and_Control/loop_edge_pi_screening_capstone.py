"""EE MENTORSHIP - BAI 281 - CC.4: OFFLINE PI SCREENING CAPSTONE.

BUOC 1 - HOP CONG CU
  Dung hai frozen identified models CB: baseline va forgetting sau drift.
  Tao FINITE grid: gain factor 0.9/1/1.1, tau factor 0.8/1/1.2,
  delay 7/10/12 samples cho moi model: tong 54 linear cases.
  Rebuild a=exp(-dt/tau), b=gain*(1-a), c=0 cho deviation coordinates.
  Screening gains duoc dinh truoc; require Schur stable tren TAT CA cases.
  Stable candidates duoc simulate step +1e-5 m/s, PI limit=0.01 m/s,
  horizon 2 s; reject neu cham limit. Chon minimum worst-case IAE:
    IAE=dt*sum(abs(reference-y[k+1]))
  Day la finite-grid ranking, khong bao dam continuum uncertainty.

BUOC 2 - BAI TOAN TU LAM
  Tu ghep CC.1..3; so candidate PI co kp qua lon voi candidate duoc chon.
  Tai sao actuator co gain/tau tot van mat on dinh neu transport delay lon?
  Doi reference thanh 0.02: saturation vo hieu hoa linear proof.

BUOC 3 - PHONG VE
  Cong thuc timing simulation giong CA: u[k] tinh tu y[k], command delayed
  u[k-d] tac dong den y[k+1]. Bo c tuong duong working in equilibrium
  deviations, KHONG tu dong bu sensor bias tren hardware. Zero state/history.
  Khong auto-apply controller; khong claim safety/robust switching/RLS
  adaptation stability. Grid va 2 s simulations khong chung minh nonlinear
  behavior. Frequency response bao tai 10 Hz, KHONG suy ra phase margin.
  CPU O(candidates*cases*(n^2+samples)), RAM O(samples+cases).

BUOC 4 - KIEM CHUNG VA GIT
  Run demos/test; update roadmap, commit/push CC.4.
  Sources: https://www.mathworks.com/help/dsp/ref/polynomialstabilitytest.html
  https://www.mathworks.com/help/control/ug/discrete-time-proportional-integral-derivative-pid-controller.html
"""

from dataclasses import dataclass
import math
from ident_edge_arx_least_squares import ARXModel
from online_edge_actuator_drift_capstone import generate_stream,track
from loop_edge_discrete_frequency_response import actuator_response
from loop_edge_backward_euler_pi import SampledPI,pi_response
from loop_edge_schur_stability import characteristic,schur


def model_grid(models):
    if not models:
        raise ValueError("Need identified models")
    cases=[]
    for model in models:
        for gain_factor in (0.9,1.0,1.1):
            for tau_factor in (0.8,1.0,1.2):
                for delay in (7,10,12):
                    a=math.exp(-model.dt/(model.tau*tau_factor))
                    cases.append(ARXModel(a,model.gain*gain_factor*(1-a),0,delay,model.dt))
    return tuple(cases)


@dataclass(frozen=True)
class StepResult:
    iae: float
    peak_ratio: float
    final_ratio: float
    saturated: bool


def simulate(model,kp,ki,reference=1e-5,samples=2000):
    if not math.isfinite(reference) or reference<=0 or not isinstance(samples,int) or not 1<=samples<=10000:
        raise ValueError("Need positive reference and 1..10000 samples")
    if model.c!=0:
        raise ValueError("Simulation requires deviation model with c=0")
    controller=SampledPI(kp,ki,model.dt)
    commands=[]
    y=peak=iae=0.0
    saturated=False
    for k in range(samples):
        command=controller.step(reference-y)
        saturated=saturated or abs(command)>=controller.limit
        commands.append(command)
        delayed=commands[k-model.delay] if k>=model.delay else 0.0
        y=model.a*y+model.b*delayed
        if not math.isfinite(y):
            raise ValueError("Simulation overflow")
        peak=max(peak,y)
        iae+=model.dt*abs(reference-y)
    return StepResult(iae,peak/reference,y/reference,saturated)


@dataclass(frozen=True)
class Candidate:
    kp: float
    ki: float
    stable_cases: int
    total_cases: int
    worst_iae: float | None
    worst_peak_ratio: float | None


def screen(cases,gains=((0.3,15.0),(0.5,30.0),(1.0,50.0),(2.0,80.0),(10.0,200.0))):
    if not cases or not gains:
        raise ValueError("Need nonempty cases and candidates")
    results=[]
    for kp,ki in gains:
        stable=sum(schur(characteristic(model,kp,ki)).status=="stable" for model in cases)
        iae=peak=None
        if stable==len(cases):
            runs=[simulate(model,kp,ki) for model in cases]
            if not any(run.saturated for run in runs):
                iae=max(run.iae for run in runs)
                peak=max(run.peak_ratio for run in runs)
        results.append(Candidate(kp,ki,stable,len(cases),iae,peak))
    accepted=[candidate for candidate in results if candidate.worst_iae is not None]
    if not accepted:
        raise ValueError("No unsaturated all-case stable candidate")
    return min(accepted,key=lambda candidate:candidate.worst_iae),tuple(results)


def run():
    commands,observations=generate_stream()
    tracking=track(commands,observations)
    cases=model_grid((tracking.baseline,tracking.forgetting))
    selected,results=screen(cases)
    return selected,results,cases


def demo():
    selected,results,cases=run()
    assert len(cases)==54 and selected.stable_cases==54
    assert results[-1].stable_cases<54 and selected.worst_iae is not None
    for candidate in results:
        score="rejected" if candidate.worst_iae is None else f"worst IAE={candidate.worst_iae:.9g} m"
        print(f"CC.4: kp={candidate.kp:g}, ki={candidate.ki:g}/s: "
              f"stable {candidate.stable_cases}/{candidate.total_cases}, {score}")
    loop=actuator_response(cases[0],10)*pi_response(selected.kp,selected.ki,cases[0].dt,10)
    print(f"CC.4: selected kp={selected.kp:g}, ki={selected.ki:g}/s, "
          f"worst peak/reference={selected.worst_peak_ratio:.6f}, |L(10 Hz)|={abs(loop):.6f}")


if __name__=="__main__":
    demo()
