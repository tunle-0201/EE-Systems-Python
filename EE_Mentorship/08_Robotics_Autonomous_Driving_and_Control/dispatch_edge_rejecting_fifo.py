"""BAI 353 - CU.1: FIFO WITH EXPLICIT FULL REJECTION.

BUOC 1 - HOP CONG CU
  Enqueue at tail, dequeue at head. Capacity1..16 bounds pending handles.
  Check full BEFORE append; never silently evict oldest work. A deque with
  maxlen automatically discards items when full, so use explicit admission.
BUOC 2 - TU LAM
  Enqueue A/B into capacity2, then C. Which requests should remain after
  rejecting C? Why could silent eviction leak an allocated owner slot?
BUOC 3 - PHONG VE
  Single caller, no locks or blocking waits. Queue capacity is separate
  from owner-slot capacity. Only generation handles, no sample arrays.
  CPU enqueue/dequeue O(1), RAM O(capacity). Empty dequeue raises.
BUOC 4 - KIEM CHUNG VA GIT
  Test FIFO order, saturation without eviction and invalid handles.
  Source: https://docs.python.org/3/library/collections.html#collections.deque
"""

from collections import deque
from recycle_edge_generation_pool import GenerationHandle


class RejectingFIFO:
    def __init__(self, capacity=8):
        if type(capacity) is not int or not 1 <= capacity <= 16:
            raise ValueError("FIFO capacity must be integer1..16")
        self._capacity = capacity
        self._items = deque()

    def __len__(self):
        return len(self._items)

    @property
    def full(self):
        return len(self) >= self._capacity

    def push(self, handle):
        if not isinstance(handle, GenerationHandle):
            raise ValueError("Generation handle required")
        if self.full:
            raise ValueError("FIFO full; existing work retained")
        self._items.append(handle)

    def pop(self):
        if not self._items:
            raise ValueError("FIFO empty")
        return self._items.popleft()


if __name__ == '__main__':
    fifo = RejectingFIFO(1)
    fifo.push(GenerationHandle(object(),0,1))
    print(f"CU.1: full={fifo.full}, dequeued generation={fifo.pop().generation}")
