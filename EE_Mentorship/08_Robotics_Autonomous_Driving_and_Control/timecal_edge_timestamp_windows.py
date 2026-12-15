"""EE MENTORSHIP - BAI 322 - CN.1: BOUNDED CALIBRATION TIMESTAMPS.

BUOC 1 - HOP CONG CU
  CM assumes exact elapsed time. Model recorded tag in local-clock seconds:
    tag = (1 + clock_error)*true_elapsed + edge_error + sample_error
  clock_error is fractional scale error, edge_error common trigger-origin
  error, sample_error independent bounded tagging error. Given |clock|<=c,
  |edge|<=e, |sample|<=j, with tag>e+j and c<1:
    time_low  = (tag-e-j)/(1+c)
    time_high = (tag+e+j)/(1-c)
  Units: c dimensionless; tag/e/j in seconds. Sum hard bounds, not RMS.

BUOC 2 - BAI TOAN TU LAM
  For tag1ms, c=0.001, e=20us, j=10us, compute physical-time window.
  Why does common trigger error not vanish by averaging15 samples?

BUOC 3 - PHONG VE
  Toy bounded tag model, not ADC aperture specification or measured clock
  quality. Voltage samples remain CM physical samples at1..15ms. Only tags
  are distorted; declared bounds must come from independent evidence.
  Reject windows crossing step origin or overlapping next sample window.
  Common-error correlations relaxed later, never claimed independent.
  CPU/RAM O(N), CM validates5..512 samples before constructing windows.

BUOC 4 - KIEM CHUNG VA GIT
  Check truth containment, scale/offset extremes and invalid budgets.
  Timing terminology: https://www.analog.com/media/en/training-seminars/tutorials/MT-007.pdf
"""

from dataclasses import dataclass, replace
import math
import random
from cal_edge_step_response_capture import StepData, generate_step
from cal_edge_log_decay_fit import validate_step


@dataclass(frozen=True)
class TaggedStep:
    data: StepData
    clock_fraction_bound: float = 0.001
    edge_bound_s: float = 20e-6
    sample_bound_s: float = 10e-6


def time_windows(capture):
    samples = validate_step(capture.data)
    c, e, j = (capture.clock_fraction_bound, capture.edge_bound_s,
               capture.sample_bound_s)
    if not all(math.isfinite(v) for v in (c, e, j)) or not (0 <= c <= 0.1 and 0 <= e <= 0.01 and 0 <= j <= 0.01):
        raise ValueError("Need clock bound0..10%, edge/sample bounds0..10ms")
    windows = tuple(((tag-e-j)/(1+c), (tag+e+j)/(1-c)) for tag, _ in samples)
    if any(not 0 < low <= high <= 1 for low, high in windows):
        raise ValueError("Physical-time windows must stay in (0,1]s")
    if any(a[1] >= b[0] for a, b in zip(windows, windows[1:])):
        raise ValueError("Cannot establish strict sample order from timing bounds")
    return windows


def generate_tagged(tau=0.003, *, clock_error=0.0008, edge_error=15e-6,
                    sample_error_bound=5e-6, clock_bound=0.001,
                    edge_bound=20e-6, sample_bound=10e-6, seed=322,
                    slow_fraction=0.0):
    if not all(math.isfinite(v) for v in (clock_error, edge_error, sample_error_bound)):
        raise ValueError("Finite injected timing errors required")
    if abs(clock_error) > clock_bound or abs(edge_error) > edge_bound or not 0 <= sample_error_bound <= sample_bound:
        raise ValueError("Injected errors exceed declared timing bounds")
    physical = generate_step(tau, seed=seed, slow_fraction=slow_fraction)
    rng = random.Random(seed+1)
    samples = tuple((t*(1+clock_error)+edge_error+rng.uniform(-sample_error_bound, sample_error_bound), v)
                    for t, v in physical.samples)
    result = TaggedStep(replace(physical, samples=samples), clock_bound, edge_bound, sample_bound)
    time_windows(result)
    return result


if __name__ == "__main__":
    print(f"CN.1: first physical-time window={time_windows(generate_tagged())[0]} s")
