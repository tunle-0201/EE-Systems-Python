"""BAI 349 - CT.1: REUSABLE SLOTS WITH NONWRAPPING GENERATIONS.

BUOC 1 - HOP CONG CU
  Handle=(owner,slot,generation). Each reuse increments generation BEFORE
  returning a handle; lookup checks all three fields and occupied status.
  Generation limit255 by default: exhausted slots are never allocated again.
  No wrap to generation1, so old handles cannot alias through counter wrap.
BUOC 2 - TU LAM
  Reuse slot0 three times. Which part distinguishes handle(0,1) from(0,3)?
  Why is uint8 counter wrap unsafe if a completion can arrive arbitrarily late?
BUOC 3 - PHONG VE
  Capacity1..16, generation limit1..255. Allocation scans O(capacity), lookup/
  release O(1), RAM O(capacity), no accumulated history. Process-local owner
  object, not authenticated/serialized identity. Single-thread caller only.
BUOC 4 - KIEM CHUNG VA GIT
  Test stale/foreign handles, capacity, release and generation exhaustion.
  Identity context: https://docs.python.org/3/reference/datamodel.html#objects-values-and-types
"""

from dataclasses import dataclass
from completion_edge_pulse_ticket import PulseTicket


@dataclass(frozen=True)
class GenerationHandle:
    owner: object
    slot: int
    generation: int


class GenerationPool:
    def __init__(self, capacity=8, generation_limit=255):
        if type(capacity) is not int or not 1 <= capacity <= 16 or type(generation_limit) is not int or not 1 <= generation_limit <= 255:
            raise ValueError("Need integer capacity1..16, generation limit1..255")
        self._owner = object()
        self._limit = generation_limit
        self._tickets = [None]*capacity
        self._generations = [0]*capacity

    def allocate(self, ticket):
        if not isinstance(ticket, PulseTicket):
            raise ValueError("Validated pulse ticket required")
        for slot, occupied in enumerate(self._tickets):
            if occupied is None and self._generations[slot] < self._limit:
                self._generations[slot] += 1
                self._tickets[slot] = ticket
                return GenerationHandle(self._owner, slot, self._generations[slot])
        raise ValueError("No free nonexhausted slot")

    def get(self, handle):
        if not isinstance(handle, GenerationHandle) or handle.owner is not self._owner or type(handle.slot) is not int or type(handle.generation) is not int:
            raise ValueError("Invalid or foreign generation handle")
        slot = handle.slot
        if not 0 <= slot < len(self._tickets) or self._tickets[slot] is None or self._generations[slot] != handle.generation:
            raise ValueError("Stale or unoccupied generation handle")
        return self._tickets[slot]

    def release(self, handle):
        self.get(handle)
        self._tickets[handle.slot] = None


if __name__ == '__main__':
    from completion_edge_health_capstone import fixtures
    pool = GenerationPool(1)
    first = pool.allocate(fixtures()[0])
    pool.release(first)
    second = pool.allocate(fixtures()[0])
    print(f"CT.1: same slot={first.slot==second.slot}, generations={first.generation},{second.generation}")
