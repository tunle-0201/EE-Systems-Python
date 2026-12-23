"""BAI 357 - CV.1: NONDECREASING EVENT TIMELINE.

BUOC 1 - HOP CONG CU
  Keep last observed monotonic seconds. Accept first/equal/later timestamps:
    now>=last; reject now<last BEFORE assigning last.
  Domain0..1e9s, finite values only. This checks ordering, not clock accuracy.
BUOC 2 - TU LAM
  Process10.5,10.5,10.6,10.55. What remains stored after the last event?
  Why must event timestamps from different clock domains not be compared?
BUOC 3 - PHONG VE
  Caller supplies truthful time, one clock domain and a single event owner.
  No actual clock read, wall-time conversion, synchronization or reset.
  CPU/RAM O(1). Equal times allow multiple events within clock resolution.
BUOC 4 - KIEM CHUNG VA GIT
  Test ordering, equal timestamps and atomic invalid-input rejection.
  Source: https://docs.python.org/3/library/time.html#time.monotonic
"""

import math


class EventTimeline:
    def __init__(self):
        self._last_s = None

    @property
    def last_s(self):
        return self._last_s

    def observe(self, now_s):
        if not math.isfinite(now_s) or not 0 <= now_s <= 1e9:
            raise ValueError("Finite event time0..1e9s required")
        if self._last_s is not None and now_s < self._last_s:
            raise ValueError("Event clock moved backwards")
        self._last_s = now_s


if __name__ == '__main__':
    timeline = EventTimeline()
    for now in (10.5,10.5,10.6):
        timeline.observe(now)
    print(f"CV.1: last={timeline.last_s} s")
