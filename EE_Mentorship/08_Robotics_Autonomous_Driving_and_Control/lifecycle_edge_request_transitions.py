"""BAI 346 - CS.2: REQUEST LIFECYCLE TRANSITIONS.

BUOC 1 - HOP CONG CU
  PENDING --start--> RUNNING --finish--> FINALIZING --success--> DONE
  PENDING/RUNNING --cancel--> CANCELLED; FINALIZING --error--> FAILED.
  DONE/CANCELLED/FAILED terminal; all unlisted transitions reject.
  Enter FINALIZING BEFORE calling result analysis to block duplicate calls.
BUOC 2 - TU LAM
  Trace start/cancel/finish and start/finish/finish. Why must cancellation
  not silently resurrect an already completed request?
BUOC 3 - PHONG VE
  Pure state policy, not a hardware abort. Single owner processes one event
  at a time; no promise of thread safety, asyncio cancellation or realtime
  preemption. CPU/RAM O(1), fixed finite transition set.
BUOC 4 - KIEM CHUNG VA GIT
  Exhaustively test all state/event combinations and terminal states.
"""

_TRANSITIONS = {('PENDING','start'):'RUNNING', ('PENDING','cancel'):'CANCELLED',
                ('RUNNING','cancel'):'CANCELLED', ('RUNNING','finish'):'FINALIZING',
                ('FINALIZING','success'):'DONE', ('FINALIZING','error'):'FAILED'}


def transition(state, event):
    try:
        return _TRANSITIONS[(state, event)]
    except (KeyError, TypeError) as error:
        raise ValueError("Illegal request lifecycle transition") from error


if __name__ == '__main__':
    state = 'PENDING'
    for event in ('start','finish','success'):
        state = transition(state,event)
    print(f"CS.2: final state={state}")
