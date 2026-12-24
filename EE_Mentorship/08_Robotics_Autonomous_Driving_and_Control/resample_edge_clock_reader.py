"""BAI 361 - CW.1: INJECTED, VALIDATED CLOCK READER.

BUOC 1 - HOP CONG CU
  A callable reader returns seconds in the SAME monotonic domain as tickets.
  sample() invokes it once, validates via CV EventTimeline, then returns now.
  New samples expose elapsed processing time that a reused timestamp hides.
BUOC 2 - TU LAM
  Feed10.52,10.7 into a request whose latest start is10.65s. Why can the
  first sample authorize dequeue but the second reject actual acquisition?
BUOC 3 - PHONG VE
  Reader must be side-effect-free with respect to dispatcher state; clock
  failures propagate. No sleep, clock conversion or hardware attestation.
  Time domain must match ticket origin. CPU/RAM O(1) excluding reader cost.
BUOC 4 - KIEM CHUNG VA GIT
  Test exact calls, backwards/nonfinite readings and reader exceptions.
  Context: https://docs.python.org/3/library/time.html#time.monotonic
"""

from event_edge_monotonic_timeline import EventTimeline


class SampledClock:
    def __init__(self, reader):
        if not callable(reader):
            raise ValueError("Callable monotonic clock reader required")
        self._reader = reader
        self._timeline = EventTimeline()

    @property
    def last_s(self):
        return self._timeline.last_s

    def sample(self):
        now = self._reader()
        self._timeline.observe(now)
        return now


if __name__ == '__main__':
    readings = iter((10.52,10.7))
    clock = SampledClock(lambda:next(readings))
    print(f"CW.1: reads={clock.sample()},{clock.sample()}")
