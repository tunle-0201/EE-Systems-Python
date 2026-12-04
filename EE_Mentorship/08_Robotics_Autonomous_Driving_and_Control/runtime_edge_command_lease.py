"""EE MENTORSHIP - BAI 288 - CE.3: COMMAND LEASE WITH LATCHED EXPIRY.

BUOC 1 - HOP CONG CU
  publish(now,release,command_code) chi chap nhan completion moi va
  response <1000 us. Lease 3000 us ke tu accepted publish (hoac startup).
  poll(now) kiem tra expiry TRUOC publish: age>=timeout -> EXPIRED chot,
  command code=0. Publish den dung expiry KHONG duoc xoa deadline da qua.
  Replay release timestamp khong refresh, late result khong refresh.
  poll phai chay doc lap voi task tre trong capstone simulation.

BUOC 2 - BAI TOAN TU LAM
  Accepted publish tai 200 us, timeout 3000 us: duoc refresh tai 3200 us
  khong? Neu PI task tre 10 ms, ai se goi poll trong khoang tre do?

BUOC 3 - PHONG VE
  Day la command-expiry policy trong simulation, KHONG STM32 IWDG reset
  emulator, STO, brake hay safety certification. Hardware IWDG co clock
  rieng; Python object KHONG tu chay neu caller dung. Gan policy nay vao
  task dang tre se khong tao independent watchdog. Command=0 van con lag
  va transport delay. Khoi tao object moi la explicit rearm cua bai hoc.
  CPU/RAM O(1); forward time contract CE.1 van bat buoc.

BUOC 4 - KIEM CHUNG VA GIT
  Test exact expiry, replay, late result, wrap va latch; commit CE.3.
  Nguon independent-clock concept: https://www.st.com/resource/en/product_training/STM32G4-WDG_TIMERS-Independent_Watchdog_IWDG.pdf
"""

from fixed_edge_signed_q_arithmetic import checked
from runtime_edge_wrapping_microsecond_timer import uint32,elapsed
from runtime_edge_periodic_deadline_gate import interval


class CommandLease:
    def __init__(self,start=0,timeout_us=3000,max_response_us=1000):
        uint32(start)
        interval(timeout_us)
        interval(max_response_us)
        if timeout_us<=max_response_us:
            raise ValueError("Lease must exceed permitted task response")
        self.timeout,self.max_response=timeout_us,max_response_us
        self.last_poll=self.refreshed=start
        self.last_release=None
        self.code=0
        self.fault=None

    def poll(self,now):
        elapsed(now,self.last_poll)
        age=elapsed(now,self.refreshed)
        if self.fault is None and age>=self.timeout:
            self.fault="EXPIRED"
            self.code=0
        self.last_poll=now
        return self.code

    def publish(self,now,release,code):
        checked(code,16)
        uint32(release)
        response=elapsed(now,release)
        elapsed(now,self.last_poll)
        # Validate all ambiguous/reversed timestamps before changing state.
        fresh=self.last_release is None or elapsed(release,self.last_release)>0
        self.poll(now)
        if self.fault is not None or not fresh or response>=self.max_response:
            return False
        self.refreshed=now
        self.last_release=release
        self.code=code
        return True


if __name__=="__main__":
    lease=CommandLease()
    lease.publish(200,0,100)
    print(f"CE.3: output before expiry={lease.poll(3199)}, at expiry={lease.poll(3200)}, fault={lease.fault}")
