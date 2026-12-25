"""BAI 365 - CX.1: RESERVE COMMAND AND PUBLICATION LATENCY.

BUOC 1 - HOP CONG CU
  Teaching pulse duration fixed100ms. Declared command delay c and result
  processing delay p reserve total horizon h=c+0.1+p. Default c20ms/p10ms.
  Latest start=confirmation+c; latest publication=confirmation+h.
BUOC 2 - TU LAM
  At confirmation10.6s/deadline10.75s, compute remaining slack after reserving
  h130ms. Can the same request launch at confirmation10.64s?
BUOC 3 - PHONG VE
  Bounds must be independently established for a real adapter. Sleep or OS
  scheduling does not establish a hard bound. No hardware command or wait;
  c/p in0..50ms exercise domain. CPU/RAM O(1), not real-time certification.
BUOC 4 - KIEM CHUNG VA GIT
  Check units, zero delays, finite/range guards and total reservation.
  Context: https://docs.python.org/3/library/time.html#time.sleep
"""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class LaunchBudget:
    command_s: float = .020
    processing_s: float = .010

    def __post_init__(self):
        if not all(math.isfinite(v) and 0 <= v <= .050 for v in (self.command_s,self.processing_s)):
            raise ValueError("Command/processing bounds must be finite0..50ms")

    @property
    def reserved_s(self):
        return self.command_s+.1+self.processing_s


if __name__ == '__main__':
    print(f"CX.1: reserved={LaunchBudget().reserved_s} s")
