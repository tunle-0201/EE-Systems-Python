"""EE MENTORSHIP - BAI 273 - CA.4: OFFLINE ACTUATOR IDENTIFICATION.

BUOC 1 - HOP CONG CU
  Plant BZ velocity lag, true gain=0.85, tau=20 ms, transport d=7 samples,
  dt=1 ms. Synthetic sensor bias +0.0002 m/s, Gaussian noise RMS 3e-6 m/s.
  generate_experiment() tao u/y: train 1500 PRBS samples, validation 1000
  PRBS samples voi seed khac, test 1500 samples tong sine 4/17 Hz.
  run() fit ARX CA.2, chon delay CA.3 tren validation, chi score test SAU
  khi model da co dinh. Khong dua metadata gain/tau/delay that cho estimator.
  Test free-run seed duy nhat y[2500]; khong feed measured y moi tick.

BUOC 2 - BAI TOAN TU LAM
  Tu ghep 3 bai; thu noise=0 va noise>0. Doi true delay/tau va thu command
  constant de thay rank failure. So model d=0 voi model duoc chon.

BUOC 3 - PHONG VE
  Dataset tao tu plant cung model family: day la software verification,
  KHONG la ket qua nhan dang hardware. Chua saturation, force contact,
  variable delay, jitter, timestamp loss, colored noise hay confidence bounds.
  Khong auto-tune/apply gains vao real actuator. OLS bi errors-in-variables
  bias nhe; held-out score khong chung minh safety/robust stability.
  CPU O(N*candidates), RAM O(N) dataset; chi tao 4000 transitions offline.

BUOC 4 - KIEM CHUNG VA GIT
  Chay demo/test va cap nhat roadmap; commit/push CA.4.
  Nguon: https://www.mathworks.com/help/ident/data-preparation.html
"""

from dataclasses import dataclass
import math
import random
from ident_edge_prbs_excitation import PRBS7
from ident_edge_arx_least_squares import fit_arx
from ident_edge_delay_model_selection import select_delay,free_run_rms
from latency_edge_velocity_lag import VelocityLag


@dataclass(frozen=True)
class Experiment:
    commands: tuple[float,...]
    observations: tuple[float,...]
    dt: float


def generate_experiment(gain=0.85,tau=0.020,delay=7,bias=0.0002,noise_std=3e-6,seed=30):
    if not all(math.isfinite(v) for v in (gain,tau,bias,noise_std)) or gain<=0 or gain*0.006>0.01 or tau<=0 or noise_std<0:
        raise ValueError("Experiment parameters khong hop le")
    if not isinstance(delay,int) or not 0<=delay<=50:
        raise ValueError("True delay phai trong 0..50")
    train,validation=PRBS7(seed=0x5D),PRBS7(seed=0x33)
    commands=[train.next() for _ in range(1500)]+[validation.next() for _ in range(1000)]
    commands += [0.004*math.sin(math.tau*4*k*0.001)+0.0015*math.sin(math.tau*17*k*0.001)
                 for k in range(1500)]
    rng=random.Random(seed)
    plant=VelocityLag(initial_position=0,tau=tau)
    observations=[bias+rng.gauss(0,noise_std)]
    for k in range(len(commands)):
        command=commands[k-delay] if k>=delay else 0
        plant.step(gain*command,0.001)
        observations.append(plant.velocity+bias+rng.gauss(0,noise_std))
    return Experiment(tuple(commands),tuple(observations),0.001)


@dataclass(frozen=True)
class IdentificationResult:
    delay: int
    tau: float
    gain: float
    sensor_bias: float
    validation_rms: float
    test_rms: float
    zero_delay_test_rms: float


def run() -> IdentificationResult:
    data=generate_experiment()
    selection=select_delay(data.commands,data.observations,1500,2500,dt=data.dt)
    model=selection.model
    test=free_run_rms(model,data.commands,data.observations,2500,4000)
    zero=fit_arx(data.commands,data.observations,1500,0,data.dt)
    zero_score=free_run_rms(zero,data.commands,data.observations,2500,4000)
    return IdentificationResult(model.delay,model.tau,model.gain,model.sensor_bias,
                                selection.validation_rms,test,zero_score)


def demo():
    result=run()
    assert result.delay==7 and abs(result.tau-0.020)<0.001
    assert abs(result.gain-0.85)<0.005 and result.test_rms<2e-5
    assert result.test_rms<result.zero_delay_test_rms/5
    print(f"CA.4: selected delay={result.delay} ms, tau={result.tau*1000:.6f} ms, "
          f"gain={result.gain:.6f}, bias={result.sensor_bias:.8f} m/s")
    print(f"CA.4: validation RMS={result.validation_rms:.8f}, held-out test={result.test_rms:.8f}, "
          f"wrong zero-delay test={result.zero_delay_test_rms:.8f} m/s")


if __name__=="__main__":
    demo()
