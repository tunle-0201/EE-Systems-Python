"""BAI 351 - CT.3: GENERATION CHECK BEFORE COMPLETION INFERENCE.

BUOC 1 - HOP CONG CU
  Resolve exact owner/slot/generation -> require RUNNING -> FINALIZING ->
  CR analysis -> DONE; exception FAILED then re-raise. Old generation gets
  REQUEST_REJECTED before lifecycle mutation or component inference.
BUOC 2 - TU LAM
  Slot0/gen1 is retired; slot0/gen2 is RUNNING. Deliver gen1 finish/cancel.
  Which checks keep gen2 unchanged, even when the payload looks valid?
BUOC 3 - PHONG VE
  Single synchronous owner, no concurrent race proof. Generation handle
  must be associated with the correct capture by the adapter, not forged.
  No durable delivery or hardware cancellation. CPU/RAM O(samples) for
  accepted inference; owner RAM stays O(capacity).
BUOC 4 - KIEM CHUNG VA GIT
  Test old/duplicate/reentrant completions and failed analysis reclamation.
"""

from completion_edge_result_gate import CompletedHealth, finalize


def finish_generation(owner, handle, record, now_s):
    try:
        ticket = owner.ticket(handle)
    except ValueError:
        return CompletedHealth(None, 'REQUEST_REJECTED')
    if owner.state(handle) != 'RUNNING':
        return CompletedHealth(None, 'REQUEST_REJECTED')
    owner.advance(handle, 'finish')
    try:
        result = finalize(ticket, record, now_s)
    except BaseException:
        owner.advance(handle, 'error')
        raise
    owner.advance(handle, 'success')
    return result


if __name__ == '__main__':
    from recycle_edge_terminal_reclamation import ReusableOwner
    from completion_edge_health_capstone import fixtures
    owner = ReusableOwner(1)
    ticket, record = fixtures()
    handle = owner.issue(ticket)
    owner.start(handle)
    print(f"CT.3: {finish_generation(owner,handle,record,10.62)}")
