"""EE MENTORSHIP - BAI 269 - BZ.5: DELAYED FORCE LOOP & LOST-DATA STOP.

BUOC 1 - HOP CONG CU
  Sensor BY 500 Hz -> timestamp channel delay 50 ms + deterministic jitter
  0..4 ms -> LPF tren acquisition samples -> PI BY 1 kHz -> slew policy
  -> velocity servo lag 20 ms -> wall BY. Tuong=2000 N/m, d=20 Ns/m.
  Khoi tao dang contact 10 N, reference 10 -> 12 -> 8 -> 10 N trong 6 s.
  simulate(aggressive=False,dropout=False) tra RMS force giay cuoi, peak force,
  fault time, command-zero time, final velocity va travel SAU fault.

BUOC 2 - BAI TOAN TU LAM
  So kp=0.001/ki=0.0005 voi kp=0.02/ki=0.001, giu plant/channel giong nhau.
  Chen mat packet 2.0..2.3 s. Phan biet luc timeout, luc command=0 va luc
  actual velocity gan 0. Vi sao khong the xem controlled ramp la STO?

BUOC 3 - PHONG VE
  Delay/jitter/dropout la kich ban deterministic, khong real Ethernet hay
  distributed clock. Model velocity servo khong co torque/force balance,
  motor inertia hoac contact impact. PI chay tren ZOH filtered force; force
  data tuoi van co the lam loop rung neu gain qua cao. Cutoff/gains/ramp
  cua demo khong dam bao robust stability/safety cho robot that.
  Guard force plant >30 N trong sim tao OVERFORCE, khong co hardware sensor
  du phong tuong ung. Sau fault van mo phong stop-tail, khong tao fault reset.
  CPU O(N log capacity), RAM O(capacity), metrics khong luu trace.

BUOC 4 - KIEM CHUNG VA GIT
  Chay demo/tests, cap nhat roadmap, commit/push BZ.5.
  Nguon delay: https://www.mathworks.com/help/control/ug/analyzing-control-systems-with-delays.html
"""

from dataclasses import dataclass
import math
from contact_edge_unilateral_wall import Wall
from contact_edge_force_sensor_calibration import ForceSensor,calibration_fixture
from contact_edge_force_pi_velocity import ForcePI
from latency_edge_timestamp_channel import TimestampChannel
from latency_edge_velocity_lag import VelocityLag
from latency_edge_force_sample_filter import ForceSamples
from latency_edge_loss_stop_policy import LossStopPolicy


@dataclass(frozen=True)
class DelayResult:
    force_rms: float
    peak_force: float
    final_force: float
    fault: str | None
    fault_time: float | None
    command_zero_time: float | None
    final_velocity: float
    post_fault_travel: float
    discarded_frames: int


def simulate(aggressive=False,dropout=False) -> DelayResult:
    wall,sensor,channel=Wall(),ForceSensor(),TimestampChannel()
    samples=ForceSamples(calibration_fixture(sensor))
    actuator=VelocityLag(wall.surface+10/wall.stiffness)
    controller=ForcePI(kp=0.02 if aggressive else 0.001,
                       ki=0.001 if aggressive else 0.0005)
    policy=LossStopPolicy()
    square=peak=travel=0.0
    count=0
    fault_time=zero_time=None
    final_force=10.0
    dt=0.001
    for cycle in range(6000):
        now=cycle*dt
        true_force=wall.force(actuator.position,actuator.velocity)
        if cycle%2==0 and not (dropout and 2.0<=now<2.3):
            frame=sensor.sample(true_force,now)
            jitter=(0.0,0.002,0.004,0.001,0.003)[(cycle//2)%5]
            channel.send(now,frame,0.050+jitter)
        arrived=channel.receive(now)
        if arrived is not None:
            try:
                samples.update(arrived)
            except ValueError:
                if policy.fault is None:
                    policy.fault="SENSOR"
        reference=10.0 if now<0.5 else (12.0 if now<2 else (8.0 if now<4 else 10.0))
        if true_force>30 and policy.fault is None:
            policy.fault="OVERFORCE"
        request=controller.step(reference,samples.force_n,dt) if samples.force_n is not None and policy.fault is None else 0.0
        command=policy.step(now,samples.last_acquired,request)
        if policy.fault is not None:
            if fault_time is None:
                fault_time=now
            if zero_time is None and abs(command)<1e-12:
                zero_time=now
        previous_position=actuator.position
        actuator.step(command,dt)
        if policy.fault is not None:
            travel+=abs(actuator.position-previous_position)
        final_force=wall.force(actuator.position,actuator.velocity)
        peak=max(peak,final_force)
        if now>=5:
            square+=(final_force-reference)**2
            count+=1
    return DelayResult(math.sqrt(square/count),peak,final_force,policy.fault,fault_time,
                       zero_time,actuator.velocity,travel,channel.discarded)


def demo():
    slow,fast,lost=simulate(),simulate(aggressive=True),simulate(dropout=True)
    assert slow.fault is None and fast.fault is None
    assert slow.force_rms<fast.force_rms and slow.force_rms<0.5
    assert lost.fault=="TIMEOUT" and abs(lost.final_velocity)<1e-8
    assert lost.command_zero_time>=lost.fault_time and lost.post_fault_travel>0
    print(f"BZ.5: last-second force RMS lower-gain={slow.force_rms:.6f} N, "
          f"aggressive={fast.force_rms:.6f} N; peak={slow.peak_force:.6f}/{fast.peak_force:.6f} N")
    print(f"BZ.5 dropout: fault={lost.fault_time:.3f} s, command zero={lost.command_zero_time:.3f} s, "
          f"travel after fault={lost.post_fault_travel:.8f} m, final v={lost.final_velocity:.3e} m/s")


if __name__=="__main__":
    demo()
