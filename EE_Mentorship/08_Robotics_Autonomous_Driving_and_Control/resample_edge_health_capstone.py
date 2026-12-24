"""BAI 364 - CW.4: PROCESSING-DELAY-AWARE HEALTH ADAPTER.

BUOC 1 - HOP CONG CU
  First request passes dequeue10.52s but fails confirmation10.7s: no pulse.
  Fresh later requests confirm at10.83/11.03/11.23s and acquire100ms pulses,
  then CR completion decides healthy/high-ESR/boundary component outcomes.
BUOC 2 - TU LAM
  Predict pulse count before running. Replace the second clock value by
  NaN and trace which resources are reclaimed before the error propagates.
BUOC 3 - PHONG VE
  Offline deterministic clock and sensor fixtures, not live hardware.
  Actual fixture start equals confirmation; a real adapter must bound the
  remaining command latency. Count budgets are not timing guarantees.
  All physical/model/error assumptions of CO/CQ still apply. O(samples).
BUOC 4 - KIEM CHUNG VA GIT
  Verify blocked processing-time expiry and PASS/FAIL/UNCERTAIN; push docs.
"""

from dataclasses import dataclass
from dispatch_edge_bounded_dispatcher import BoundedDispatcher
from resample_edge_clock_reader import SampledClock
from resample_edge_sampled_drain import drain_sampled
from completion_edge_pulse_ticket import PulseTicket
from completion_edge_capture_record import CompletedPulse
from evidence_edge_bound_health_capstone import evidence_fixtures
from pulsetime_edge_tagged_capture import generate_timed


@dataclass(frozen=True)
class ResampledDemo:
    blocked_reason: str
    statuses: tuple[str, ...]
    confirmed_starts: tuple[float, ...]


def run():
    dispatcher = BoundedDispatcher(1,1)
    calibration, reference = evidence_fixtures()
    readings = iter((10.52,10.7,10.82,10.83,11.02,11.03,11.22,11.23))
    clock = SampledClock(lambda:next(readings))
    dispatcher.submit(PulseTicket(calibration,reference,calibration.identity,10.5))
    blocked = drain_sampled(dispatcher,clock)
    assert blocked.handle is None and blocked.rejected == 1
    statuses, starts = [], []
    for issued, esr in ((10.8,.5),(11.0,1.04),(11.2,1)):
        ticket = PulseTicket(calibration,reference,calibration.identity,issued)
        handle = dispatcher.submit(ticket)
        ready = drain_sampled(dispatcher,clock)
        assert ready.status == 'READY' and ready.handle == handle
        start = ready.started_s
        capture = generate_timed(esr=esr,tau=.00303,seed=364)
        record = CompletedPulse(ticket.identity,start,start+.1,capture)
        statuses.append(dispatcher.complete(handle,record,start+.12).status)
        starts.append(start)
    return ResampledDemo(blocked.last_rejection,tuple(statuses),tuple(starts))


if __name__ == '__main__':
    demo = run()
    assert demo.blocked_reason == 'CONFIRM_DEADLINE_REJECTED'
    assert demo.statuses == ('PASS','FAIL','UNCERTAIN')
    print(f"CW.4: {demo}")
