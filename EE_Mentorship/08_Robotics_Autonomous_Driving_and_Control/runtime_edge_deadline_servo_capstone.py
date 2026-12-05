"""EE MENTORSHIP - BAI 289 - CE.4: TIMED FIXED-POINT SERVO & STALL INJECTION.

BUOC 1 - HOP CONG CU
  Virtual time 100-us grid, 300 ms total. Releases 1 ms, normal execution
  200 us; ADC snapshot at start, PI update/publication ONLY at on-time finish.
  Chon task release 100 ms de inject 10-ms stall. Lease 3 ms duoc poll
  moi 100 us boi independent SIMULATOR, ke ca CPU task dang busy.
  Deadline miss -> khong update integral/refresh command. Skip backlog.
  Output zero sau expiry; command transport delay 7 ms roi BZ exact lag
  tau=20 ms, gain=0.85. ADC/CD fixed PI, target +0.003 m/s.
  Chay clock start=0 va start=0xffff0000 de kiem tra wrap invariance.
  Optional observer(now,command_code,true_velocity,expired) duoc goi moi
  100 us TRUOC plant step, de CF capture coherent snapshot tai now.
  Callback synchronous chi de mo phong/logging; overhead chua duoc model.

BUOC 2 - BAI TOAN TU LAM
  Last publish truoc stall tai 99.2 ms: tu tinh expiry 102.2 ms. Du doan
  vi sao velocity chua zero ngay tai expiry. Doi poll sang task PI de
  thay watchdog khong the hoat dong khi task tre (khong lam trong demo).

BUOC 3 - PHONG VE
  Execution times la input kich ban, KHONG WCET benchmark/FreeRTOS port.
  Independent poll chi la simulation assumption; hardware can timer/peripheral
  watchdog va output handling thuc. Post-expiry commands khong duoc rearm.
  Plant van la velocity surrogate, khong torque/force/STO. Arrival time,
  sample time va release time duoc tach; fixed integral dt=1ms chi update
  jobs on time. Khong claim closed-loop stability voi timing failure.
  CPU/RAM O(simulated ticks), discrete events all align to 100 us.

BUOC 4 - KIEM CHUNG VA GIT
  Test nominal/stall, expiry truoc task finish, frozen PI, stop-tail va wrap.
  Sources: https://www.freertos.org/Documentation/02-Kernel/04-API-references/02-Task-control/03-xTaskDelayUntil
  https://www.st.com/resource/en/product_training/STM32G4-WDG_TIMERS-Independent_Watchdog_IWDG.pdf
"""

from dataclasses import dataclass
import math
from fixed_edge_signed_q_arithmetic import SIGNAL
from fixed_edge_wide_integral_pi import FixedPI
from fixed_edge_bipolar_adc_feedback import BipolarADC,encode_error
from latency_edge_velocity_lag import VelocityLag
from runtime_edge_wrapping_microsecond_timer import uint32,add_us
from runtime_edge_periodic_deadline_gate import PeriodicRelease,completion
from runtime_edge_command_lease import CommandLease


@dataclass(frozen=True)
class TimingRun:
    stall: bool
    expiry_us: int | None
    missed_deadlines: int
    skipped_releases: int
    accepted_commands: int
    final_velocity: float
    stop_tail_m: float
    integral_after_expiry_change: int
    nominal_rms: float | None


def run(stall=False,start=0,observer=None):
    if type(stall) is not bool:
        raise ValueError("stall must be boolean")
    uint32(start)
    if observer is not None and not callable(observer):
        raise ValueError("Observer must be callable or None")
    scheduler=PeriodicRelease(start)
    lease=CommandLease(start)
    adc=BipolarADC()
    zero=adc.read(0,bias=0.0002).code
    controller=FixedPI()
    plant=VelocityLag(initial_position=0)
    pending=None
    commands=[]
    errors=[]
    expiry=position_at_expiry=integral_at_expiry=None
    missed=skipped=accepted=0
    for tick in range(3000):
        time_us=tick*100
        now=add_us(start,time_us)
        lease.poll(now)
        if lease.fault is not None and expiry is None:
            expiry=time_us
            position_at_expiry=plant.position
            integral_at_expiry=controller.integral
        if pending is not None and pending[0]==time_us:
            _,release,error_code=pending
            if completion(release,now).on_time:
                if lease.fault is None:
                    result=controller.step(error_code)
                    accepted+=lease.publish(now,release,result.code)
            else:
                missed+=1
            pending=None
        if pending is None:
            release=scheduler.poll(now)
            if release is not None:
                skipped+=release.skipped
                if lease.fault is None:
                    reading=adc.read(plant.velocity,bias=0.0002)
                    measured=adc.decode(reading.code,zero)
                    error=encode_error(0.003,measured)
                    if reading.clipped or error.signal_clipped or error.difference_clipped:
                        raise ValueError("Unexpected nominal feedback clipping")
                    duration=10000 if stall and time_us==100000 else 200
                    pending=(time_us+duration,release.scheduled,error.code)
        command_code=lease.poll(now)
        if observer is not None:
            observer(now,command_code,plant.velocity,lease.fault is not None)
        command=SIGNAL.decode(command_code)*0.01
        commands.append(command)
        delayed=commands[tick-70] if tick>=70 else 0.0
        plant.step(0.85*delayed,0.0001)
        if time_us>=200000:
            errors.append((0.003-plant.velocity)**2)
    return TimingRun(stall,expiry,missed,skipped,accepted,plant.velocity,
                     0.0 if expiry is None else plant.position-position_at_expiry,
                     0 if expiry is None else controller.integral-integral_at_expiry,
                     None if stall else math.sqrt(sum(errors)/len(errors)))


def demo():
    for stalled in (False,True):
        result=run(stalled)
        assert result==run(stalled,start=0xffff0000)
        if stalled:
            assert result.expiry_us==102200 and result.missed_deadlines==1
            assert result.integral_after_expiry_change==0 and result.stop_tail_m>0
            assert abs(result.final_velocity)<1e-6
        else:
            assert result.expiry_us is None and result.nominal_rms<1e-5
        print(f"CE.4: {result}")


if __name__=="__main__":
    demo()
