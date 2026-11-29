"""EE MENTORSHIP - BAI 267 - BZ.3: FORCE LPF ON FRESH ACQUISITIONS.

BUOC 1 - HOP CONG CU
  ForceSamples(calibration,cutoff_hz=80).update(frame) giai ma sensor BY,
  tinh dt_sample=t_acq_new-t_acq_old, KHONG dung arrival interval:
    alpha=1-exp(-2*pi*cutoff_hz*dt_sample)
    filtered += alpha*(new_force-filtered)
  Mau dau khoi tao truc tiep. age(now)=now-last_acquired. Khong co mau moi
  thi caller GIU force filtered (ZOH), khong update LPF voi timestamp gia.

BUOC 2 - BAI TOAN TU LAM
  Sensor 500 Hz, controller 1 kHz; chen delay jitter. So alpha tu acquisition
  clock voi alpha tu arrival clock. Thu hai frame trung t_acq.

BUOC 3 - PHONG VE
  Filter them phase lag, khong xoa transport delay. Channel BZ.1 bo reorder
  truoc filter, duplicate/new-time-invalid bi reject. Khi ZOH, age van tang;
  policy BZ.4 quyet dinh khi nao khong duoc tiep tuc regulate. CPU/RAM O(1).

BUOC 4 - KIEM CHUNG VA GIT
  Chay demo/test nonuniform sample dt va age; commit/push BZ.3.
  Nguon force filtering: https://modernrobotics.northwestern.edu/nu-gm-book-resource/11-5-force-control/
"""

import math
from contact_edge_force_sensor_calibration import ForceCalibration,ForceFrame


class ForceSamples:
    def __init__(self,calibration: ForceCalibration,cutoff_hz: float=80):
        if not math.isfinite(cutoff_hz) or cutoff_hz<=0:
            raise ValueError("LPF cutoff phai duong")
        self.calibration,self.cutoff_hz=calibration,cutoff_hz
        self.force_n=self.last_acquired=None

    def update(self,frame: ForceFrame) -> float:
        time=frame.acquired_at
        if not math.isfinite(time) or (self.last_acquired is not None and time<=self.last_acquired):
            raise ValueError("Acquisition time phai tang")
        force=self.calibration.decode(frame)
        if self.force_n is None:
            filtered=force
        else:
            alpha=-math.expm1(-math.tau*self.cutoff_hz*(time-self.last_acquired))
            filtered=self.force_n+alpha*(force-self.force_n)
        self.force_n,self.last_acquired=filtered,time
        return filtered

    def age(self,now: float) -> float | None:
        if not math.isfinite(now) or (self.last_acquired is not None and now<self.last_acquired):
            raise ValueError("Age clock khong hop le")
        return None if self.last_acquired is None else now-self.last_acquired


if __name__=="__main__":
    from contact_edge_force_sensor_calibration import ForceSensor,calibration_fixture
    sensor=ForceSensor()
    samples=ForceSamples(calibration_fixture(sensor))
    samples.update(sensor.sample(10,0))
    samples.update(sensor.sample(12,0.002))
    print(f"BZ.3: filtered={samples.force_n:.6f} N, held sample age={samples.age(0.010):.6f} s")
