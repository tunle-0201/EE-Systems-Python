"""BAI 350 - CT.2: RECLAIM ONLY TERMINAL REQUESTS.

BUOC 1 - HOP CONG CU
  Store one lifecycle state per pool slot. CS transitions govern start,
  cancel and completion; retire only DONE/CANCELLED/FAILED. Retire clears
  ticket/state but leaves generation counter, so stale accesses reject.
BUOC 2 - TU LAM
  Try retire in PENDING, RUNNING and FINALIZING. What breaks if a running
  request loses its slot while an acquisition callback still uses it?
BUOC 3 - PHONG VE
  Terminal retirement permits reuse; it does not stop hardware. All state
  reads/transitions validate generation first. No locks, persistence or
  batch reset while completions are in flight. CPU allocation O(capacity),
  other operations O(1), RAM O(capacity), no dictionary of retired handles.
BUOC 4 - KIEM CHUNG VA GIT
  Test each state, stale cancel and bounded storage across many reuses.
"""

from recycle_edge_generation_pool import GenerationPool
from lifecycle_edge_request_transitions import transition


class ReusableOwner:
    def __init__(self, capacity=8, generation_limit=255):
        self._pool = GenerationPool(capacity, generation_limit)
        self._states = [None]*capacity

    def issue(self, ticket):
        handle = self._pool.allocate(ticket)
        self._states[handle.slot] = 'PENDING'
        return handle

    def ticket(self, handle):
        return self._pool.get(handle)

    def state(self, handle):
        self.ticket(handle)
        return self._states[handle.slot]

    def advance(self, handle, event):
        self._states[handle.slot] = transition(self.state(handle), event)

    def start(self, handle):
        self.advance(handle, 'start')

    def cancel(self, handle):
        self.advance(handle, 'cancel')

    def retire(self, handle):
        if self.state(handle) not in ('DONE','CANCELLED','FAILED'):
            raise ValueError("Cannot retire a nonterminal request")
        self._pool.release(handle)
        self._states[handle.slot] = None


if __name__ == '__main__':
    from completion_edge_health_capstone import fixtures
    owner = ReusableOwner(1)
    first = owner.issue(fixtures()[0])
    owner.cancel(first)
    owner.retire(first)
    print(f"CT.2: next generation={owner.issue(fixtures()[0]).generation}")
