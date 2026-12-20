"""BAI 347 - CS.3: SINGLE-OWNER AT-MOST-ONCE COMPLETION PROCESSING.

BUOC 1 - HOP CONG CU
  Owner registers CR tickets, tracks CS states and consumes a RUNNING request
  before CR inference. Cancelled/pending/done/failed/unknown completions return
  REQUEST_REJECTED without old bounds. Normal CR rejection still consumes
  the request. Analysis exception -> FAILED terminal state, then re-raise.
BUOC 2 - TU LAM
  If inference raises after finish arrives, should duplicate finish retry?
  Why is at-most-once inference different from durable exactly-once delivery?
BUOC 3 - PHONG VE
  Synchronous single-thread owner; logical start does not operate hardware.
  No persistence, lock, cancellation of physical current source or protection
  from falsely labeled records. Hardware adapter must associate handle with
  the correct capture. RAM O(capacity), CPU O(samples) for accepted finish.
BUOC 4 - KIEM CHUNG VA GIT
  Check duplicates, cancellations, failure cleanup and reentrant completion.
  Cancellation context: https://docs.python.org/3/library/asyncio-task.html#task-cancellation
"""

from lifecycle_edge_bounded_requests import RequestTable
from lifecycle_edge_request_transitions import transition
from completion_edge_result_gate import CompletedHealth, finalize


class CompletionOwner:
    def __init__(self, capacity=8):
        self._table = RequestTable(capacity)
        self._states = {}

    def issue(self, ticket):
        handle = self._table.add(ticket)
        self._states[handle] = 'PENDING'
        return handle

    def state(self, handle):
        self._table.get(handle)
        return self._states[handle]

    def start(self, handle):
        self._states[handle] = transition(self.state(handle), 'start')

    def cancel(self, handle):
        self._states[handle] = transition(self.state(handle), 'cancel')

    def finish(self, handle, record, now_s):
        try:
            ticket = self._table.get(handle)
        except ValueError:
            return CompletedHealth(None, 'REQUEST_REJECTED')
        if self._states[handle] != 'RUNNING':
            return CompletedHealth(None, 'REQUEST_REJECTED')
        self._states[handle] = transition(self._states[handle], 'finish')
        try:
            result = finalize(ticket, record, now_s)
        except BaseException:
            self._states[handle] = transition(self._states[handle], 'error')
            raise
        self._states[handle] = transition(self._states[handle], 'success')
        return result


if __name__ == '__main__':
    from completion_edge_health_capstone import fixtures
    ticket, record = fixtures()
    owner = CompletionOwner()
    handle = owner.issue(ticket)
    owner.start(handle)
    print(f"CS.3: {owner.finish(handle,record,10.62)}, state={owner.state(handle)}")
