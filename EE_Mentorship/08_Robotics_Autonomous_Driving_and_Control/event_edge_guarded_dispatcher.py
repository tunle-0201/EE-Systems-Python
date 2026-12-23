"""BAI 359 - CV.3: TIMELINE-GUARDED DISPATCH OPERATIONS.

BUOC 1 - HOP CONG CU
  Wrap CU submit/cancel/complete and CV budgeted drain. Observe action time
  before any queue/owner mutation; a backwards event cannot consume a handle.
  A correctly ordered action that fails capacity/state checks still advances
  the timeline: that failed attempt really occurred, time is not rolled back.
BUOC 2 - TU LAM
  Submit10.5, drain10.52, complete10.64, cancel10.6. Which operation rejects
  and which resource states should remain intact?
BUOC 3 - PHONG VE
  Single synchronous owner and trusted monotonic timestamps. This adds event
  ordering, not capture-time attestation or actual scheduling. CU/CR still
  handle deadlines, generation checks and completion bounds. RAM O(capacity).
BUOC 4 - KIEM CHUNG VA GIT
  Verify backwards actions never invoke wrapped dispatcher methods.
"""

from completion_edge_pulse_ticket import PulseTicket
from dispatch_edge_bounded_dispatcher import BoundedDispatcher
from event_edge_monotonic_timeline import EventTimeline
from event_edge_budgeted_drain import drain_ready, validate_budget


class GuardedDispatcher:
    def __init__(self, slots=8, queue_capacity=8, generation_limit=255):
        self._dispatcher = BoundedDispatcher(slots,queue_capacity,generation_limit)
        self._timeline = EventTimeline()

    @property
    def queued(self):
        return self._dispatcher.queued

    @property
    def last_s(self):
        return self._timeline.last_s

    def submit(self, ticket, now_s):
        if not isinstance(ticket,PulseTicket) or now_s < ticket.issued_s:
            raise ValueError("Ticket must exist before submission")
        self._timeline.observe(now_s)
        return self._dispatcher.submit(ticket)

    def cancel(self, handle, now_s):
        self._timeline.observe(now_s)
        self._dispatcher.cancel(handle)

    def next_ready(self, now_s, *, budget=4):
        validate_budget(budget)
        self._timeline.observe(now_s)
        return drain_ready(self._dispatcher,now_s,budget=budget)

    def complete(self, handle, record, now_s):
        self._timeline.observe(now_s)
        return self._dispatcher.complete(handle,record,now_s)


if __name__ == '__main__':
    from completion_edge_health_capstone import fixtures
    dispatcher = GuardedDispatcher()
    dispatcher.submit(fixtures()[0],10.5)
    print(f"CV.3: {dispatcher.next_ready(10.52)}, last={dispatcher.last_s}")
