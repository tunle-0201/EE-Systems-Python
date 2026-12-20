"""BAI 345 - CS.1: BOUNDED REQUEST TABLE WITH OWNER-SCOPED HANDLES.

BUOC 1 - HOP CONG CU
  Table capacity1..16, append-only for one batch. Handle=(owner,sequence).
  Sequence increases1..capacity; entries, including retired ones, stay in
  the table, so an old handle cannot alias a new request in this batch.
  Different tables have distinct process-local owner objects.
BUOC 2 - TU LAM
  Why can recycling slot0 immediately after cancellation misassociate a
  delayed completion? What should a full table do instead of evicting?
BUOC 3 - PHONG VE
  No persistence, wire serialization, restart recovery or authentication.
  Handle belongs to this in-memory table only. Caller must retain owner
  while completions may arrive. Average CPU O(1), RAM O(capacity) <=16.
BUOC 4 - KIEM CHUNG VA GIT
  Test saturation atomicity, foreign handles and monotonically increasing IDs.
"""

from dataclasses import dataclass
from completion_edge_pulse_ticket import PulseTicket


@dataclass(frozen=True)
class RequestHandle:
    owner: object
    sequence: int


class RequestTable:
    def __init__(self, capacity=8):
        if type(capacity) is not int or not 1 <= capacity <= 16:
            raise ValueError("Capacity must be integer1..16")
        self._capacity = capacity
        self._owner = object()
        self._tickets = {}

    def add(self, ticket):
        if not isinstance(ticket, PulseTicket):
            raise ValueError("Validated pulse ticket required")
        if len(self._tickets) >= self._capacity:
            raise ValueError("Request table full; no eviction or handle reuse")
        sequence = len(self._tickets)+1
        self._tickets[sequence] = ticket
        return RequestHandle(self._owner, sequence)

    def get(self, handle):
        if not isinstance(handle, RequestHandle) or handle.owner is not self._owner or type(handle.sequence) is not int or handle.sequence not in self._tickets:
            raise ValueError("Unknown or foreign request handle")
        return self._tickets[handle.sequence]


if __name__ == '__main__':
    from completion_edge_health_capstone import fixtures
    table = RequestTable()
    handle = table.add(fixtures()[0])
    print(f"CS.1: sequence={handle.sequence}, deadline={table.get(handle).deadline_s}")
