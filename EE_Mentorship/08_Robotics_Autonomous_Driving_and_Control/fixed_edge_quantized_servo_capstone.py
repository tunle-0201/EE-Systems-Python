"""EE MENTORSHIP - BAI 285 - CD.4: FLOAT/FIXED/ADC SERVO COMPARISON.

BUOC 1 - HOP CONG CU
  Reuse CA offline fit, CC PI kp=1/ki=50/s, dt=1 ms. Pure deviation plant
  (c=0); sensor offset duoc inject rieng o ADC. Test delay=7 va12 samples.
  Reference +0.003 m/s 2 s, roi -0.002 m/s 2 s. Ba runs doc lap:
    float ideal: CC SampledPI, perfect measurement
    fixed ideal: integer PI, perfect velocity truoc SIGNAL quantization
    fixed ADC: 12-bit ADC, FS=0.012, bias=0.0002, zero-code calibrated
  Moi tick u[k] tu y[k], plant y[k+1]=a*y[k]+b*u[k-d].
  RMS measured against TRUE velocity, only last 500 samples moi plateau.
  ripple_pp la max-min true velocity trong 500 samples CUOI.

BUOC 2 - BAI TOAN TU LAM
  So error/ripple, command limit counts va clipping counts. Tai sao
  accumulator F27 giai deadband tiny-error nhung khong bo duoc ADC LSB?

BUOC 3 - PHONG VE
  Synthetic float plant + explicitly bounded integer controller; khong
  MCU benchmark hay bit-exact CMSIS port. Khong noise, jitter, voltage,
  torque, current hay INL/DNL. Fixed/ADC nonlinear dynamics KHONG duoc
  bao dam boi Schur test CC. Clipping duoc report; demo assert no clipping
  trong nominal runs. ADC clip can supervisory policy o hardware.
  CPU O(samples), RAM O(samples); gains khong tu dong apply vao device.

BUOC 4 - KIEM CHUNG VA GIT
  Run demos/test, update indexes va commit/push CD.4.
  Sources: https://arm-software.github.io/CMSIS-DSP/main/group__PID.html
  https://wiki.analog.com/university/courses/electronics/text/chapter-20
"""

from dataclasses import dataclass
import math
from ident_edge_actuator_identification_capstone import generate_experiment
from ident_edge_arx_least_squares import ARXModel,fit_arx
from loop_edge_backward_euler_pi import SampledPI
from fixed_edge_signed_q_arithmetic import SIGNAL
from fixed_edge_wide_integral_pi import FixedPI
from fixed_edge_bipolar_adc_feedback import BipolarADC,encode_error


@dataclass(frozen=True)
class QuantizedRun:
    mode: str
    delay: int
    rms: float
    ripple_pp: float
    command_peak: float
    limited_ticks: int
    clipping_ticks: int


def simulate(model,mode):
    if mode not in ("float","fixed","adc") or model.c!=0 or model.dt!=0.001:
        raise ValueError("Need known mode and 1 ms deviation model")
    adc=BipolarADC()
    zero=adc.read(0,bias=0.0002)
    controller=SampledPI(1,50) if mode=="float" else FixedPI()
    commands=[]
    outputs=[]
    squared=[]
    y=0.0
    limited=clipping=0
    for k in range(4000):
        reference=0.003 if k<2000 else -0.002
        measured=y
        clipped=False
        if mode=="adc":
            reading=adc.read(y,bias=0.0002)
            measured=adc.decode(reading.code,zero.code)
            clipped=reading.clipped
        if mode=="float":
            command=controller.step(reference-measured)
            limited+=abs(command)>=controller.limit
        else:
            error=encode_error(reference,measured)
            result=controller.step(error.code)
            command=SIGNAL.decode(result.code)*0.01
            limited+=result.limited
            clipped=clipped or error.signal_clipped or error.difference_clipped
        clipping+=clipped
        commands.append(command)
        delayed=commands[k-model.delay] if k>=model.delay else 0.0
        y=model.a*y+model.b*delayed
        outputs.append(y)
        if 1500<=k<2000 or k>=3500:
            squared.append((reference-y)**2)
    return QuantizedRun(mode,model.delay,math.sqrt(sum(squared)/len(squared)),
                        max(outputs[-500:])-min(outputs[-500:]),
                        max(map(abs,commands)),limited,clipping)


def run():
    data=generate_experiment()
    model=fit_arx(data.commands,data.observations,1500,7)
    return tuple(simulate(ARXModel(model.a,model.b,0,delay,model.dt),mode)
                 for delay in (7,12) for mode in ("float","fixed","adc"))


def demo():
    results=run()
    for result in results:
        assert result.clipping_ticks==0 and result.limited_ticks==0
        assert result.rms<1e-5 and result.command_peak<0.01
        print(f"CD.4: d={result.delay}, {result.mode:5s}: true RMS={result.rms:.10g} m/s, "
              f"ripple_pp={result.ripple_pp:.10g} m/s, peak command={result.command_peak:.8f} m/s")


if __name__=="__main__":
    demo()
