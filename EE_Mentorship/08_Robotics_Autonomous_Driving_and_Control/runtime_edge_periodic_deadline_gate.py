"""EE MENTORSHIP - BAI 287 - CE.2: PHASE-LOCKED RELEASE & DEADLINE GATE.

BUOC 1 - HOP CONG CU
  Period=1000 us. Lich release theo previous scheduled release+period,
  KHONG theo completion+period (cach sau tao drift theo execution time).
  poll(now) tra latest release <=now, skipped la so release cu bi bo.
  Policy SKIP backlog; day la lua chon bai hoc, khong mo phong tat ca
  behavior cua xTaskDelayUntil. Caller chi poll scheduler khi CPU idle.
  completion(release,finish,deadline_us): response=elapsed(finish,release),
    on_time = response < deadline_us; slack=deadline_us-response.
  Tai exact deadline bi reject theo policy; measured execution duration
  KHAC worst-case execution time (WCET) da duoc phan tich/chung minh.

BUOC 2 - BAI TOAN TU LAM
  Finish 200 us sau release: tinh next release voi absolute va relative
  delay. CPU tre 3.4 periods: bo bao nhieu releases, lay release nao?

BUOC 3 - PHONG VE
  Period/deadline 1..1e6 us, forward polls theo half-range CE.1. Duplicate
  poll cung tick khong phat release lan nua; late completion khong duoc
  commit PI state/refresh lease. CPU/RAM O(1), khong replay backlog loop.

BUOC 4 - KIEM CHUNG VA GIT
  Test phase drift, skip count, exact deadline, wrap/atomic reject; commit CE.2.
  Nguon: https://www.freertos.org/Documentation/02-Kernel/04-API-references/02-Task-control/03-xTaskDelayUntil
"""

from dataclasses import dataclass
from runtime_edge_wrapping_microsecond_timer import uint32,add_us,elapsed,reached


def interval(value):
    if type(value) is not int or not 1<=value<=1_000_000:
        raise ValueError("Interval must be 1..1000000 us")
    return value


@dataclass(frozen=True)
class Release:
    scheduled: int
    skipped: int


class PeriodicRelease:
    def __init__(self,start=0,period_us=1000):
        self.next=uint32(start)
        self.period=interval(period_us)
        self.last_poll=start

    def poll(self,now):
        elapsed(now,self.last_poll)
        if not reached(now,self.next):
            self.last_poll=now
            return None
        skipped=elapsed(now,self.next)//self.period
        scheduled=add_us(self.next,skipped*self.period)
        self.next=add_us(scheduled,self.period)
        self.last_poll=now
        return Release(scheduled,skipped)


@dataclass(frozen=True)
class Completion:
    response_us: int
    slack_us: int
    on_time: bool


def completion(release,finish,deadline_us=1000):
    deadline_us=interval(deadline_us)
    response=elapsed(finish,release)
    return Completion(response,deadline_us-response,response<deadline_us)


if __name__=="__main__":
    scheduler=PeriodicRelease()
    print(f"CE.2: first={scheduler.poll(0)}, late poll={scheduler.poll(3400)}")
    print(f"CE.2: exact deadline={completion(0,1000)}")
