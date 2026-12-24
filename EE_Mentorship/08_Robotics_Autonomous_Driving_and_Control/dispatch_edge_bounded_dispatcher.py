"""BAI 355 - CU.3: BOUNDED SINGLE-OWNER DISPATCHER.

BUOC 1 - HOP CONG CU
  Submit checks FIFO space before CT allocation, then enqueues handle.
  start_next consumes AT MOST ONE entry: invalid/stale entry is rejected;
  expired pending request is cancelled/retired; READY request becomes RUNNING.
  Complete uses CT/CR then reclaims terminal slot, even on analysis exception.
BUOC 2 - TU LAM
  Cancel a queued request, reuse its slot, then dequeue its old handle.
  Explain why the new generation must remain untouched. Does an empty FIFO
  imply the owner has room when an acquisition is still RUNNING?
BUOC 3 - PHONG VE
  Single synchronous caller, no scheduler, lock or hardware command. Cancel
  retires a handle but its stale FIFO entry remains until dequeued, consuming
  queue capacity meanwhile. Rejecting full queue never burns a generation.
  CPU submit O(slots), next O(1), complete O(samples); RAM O(queue+slots).
BUOC 4 - KIEM CHUNG VA GIT
  Test resource conservation, stale work and no pulse for rejected admission.
"""

from dataclasses import dataclass
import math
from recycle_edge_generation_pool import GenerationHandle
from recycle_edge_terminal_reclamation import ReusableOwner
from recycle_edge_generation_completion import finish_generation
from dispatch_edge_rejecting_fifo import RejectingFIFO
from dispatch_edge_start_admission import can_start


@dataclass(frozen=True)
class DispatchStart:
    handle: GenerationHandle | None
    status: str


class BoundedDispatcher:
    def __init__(self, slots=8, queue_capacity=8, generation_limit=255):
        self._owner = ReusableOwner(slots,generation_limit)
        self._queue = RejectingFIFO(queue_capacity)

    @property
    def queued(self):
        return len(self._queue)

    def submit(self, ticket):
        if self._queue.full:
            raise ValueError("FIFO full before slot allocation")
        handle = self._owner.issue(ticket)
        self._queue.push(handle)
        return handle

    def cancel(self, handle):
        self._owner.cancel(handle)
        self._owner.retire(handle)

    def running_ticket(self, handle):
        """Read-only view for an adapter's final pre-acquisition check."""
        if self._owner.state(handle) != 'RUNNING':
            raise ValueError("Request is not running")
        return self._owner.ticket(handle)

    def start_next(self, now_s):
        if not math.isfinite(now_s) or not 0 <= now_s <= 1e9:
            raise ValueError("Finite monotonic dequeue time required")
        if not self.queued:
            return DispatchStart(None,'EMPTY')
        handle = self._queue.pop()
        status = can_start(self._owner,handle,now_s)
        if status == 'READY':
            self._owner.start(handle)
            return DispatchStart(handle,'READY')
        if status != 'QUEUE_ENTRY_REJECTED':
            self.cancel(handle)
        return DispatchStart(None,status)

    def complete(self, handle, record, now_s):
        try:
            return finish_generation(self._owner,handle,record,now_s)
        finally:
            try:
                state = self._owner.state(handle)
            except ValueError:
                state = None
            if state in ('DONE','CANCELLED','FAILED'):
                self._owner.retire(handle)


if __name__ == '__main__':
    from completion_edge_health_capstone import fixtures
    dispatcher = BoundedDispatcher(1,1)
    dispatcher.submit(fixtures()[0])
    print(f"CU.3: {dispatcher.start_next(10.7)}, queued={dispatcher.queued}")
