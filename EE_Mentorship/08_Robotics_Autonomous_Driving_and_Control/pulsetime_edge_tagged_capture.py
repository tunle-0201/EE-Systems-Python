"""EE MENTORSHIP - BAI 326 - CO.1: PULSE PHYSICAL-TIME WINDOWS.

BUOC 1 - HOP CONG CU
  Apply CN time-tag model to the SEPARATE capacitor pulse acquisition:
    tag=(1+clock_error)*physical_time+edge_error+sample_error
    time_low=(tag-e-j)/(1+c); time_high=(tag+e+j)/(1-c)
  c is a fractional clock bound; e/j are hard bounds in local seconds.
  Each loaded voltage belongs to an unknown physical time in its window.
  Never treat a recorded tag as the exact capacitor discharge duration.

BUOC 2 - BAI TOAN TU LAM
  For a26ms tag and c=0.001/e20us/j10us, calculate time_low. If tau_high
  is3.25ms, can you guarantee this sample has waited at least8*tau_high?

BUOC 3 - PHONG VE
  Distort CL tags, retaining voltages generated at true1..100ms. This is
  an offline synthetic experiment; no current-source command. Bounds must
  be independently established. Reject origin crossing, ambiguous sample
  order, invalid voltage/error/current data. No RMS-to-hard-bound claim.
  Reuse CN model algebra but pulse validation is distinct from step data.
  CPU/RAM O(N), 5..512 ordered samples, physical windows inside(0,1]s.

BUOC 4 - KIEM CHUNG VA GIT
  Verify inverse-clock containment at injected bounds and invalid inputs.
  Timing context: https://www.analog.com/media/en/training-seminars/tutorials/MT-007.pdf
"""

from dataclasses import dataclass, replace
import math
import random
from pulse_edge_capacitor_measurement import PulseData
from pulse_edge_capacitance_esr_fit import validate
from afe_edge_exact_ramp_filter import generate_filtered


@dataclass(frozen=True)
class TimedPulse:
    data: PulseData
    clock_fraction_bound: float = 0.001
    edge_bound_s: float = 20e-6
    sample_bound_s: float = 10e-6


def pulse_windows(capture):
    data = capture.data
    samples = validate(data)
    c, e, j = capture.clock_fraction_bound, capture.edge_bound_s, capture.sample_bound_s
    if not all(math.isfinite(v) for v in (c, e, j, data.voltage_error_bound)):
        raise ValueError("Finite timing and voltage error bounds required")
    if not (0 <= c <= 0.1 and 0 <= e <= 0.01 and 0 <= j <= 0.01 and data.voltage_error_bound >= 0):
        raise ValueError("Invalid pulse instrument bounds")
    if not all(0 <= v <= 5 for v in (data.pre_voltage, *[v for _, v in samples])):
        raise ValueError("Pulse voltages outside0..5V teaching domain")
    windows = tuple(((tag-e-j)/(1+c), (tag+e+j)/(1-c)) for tag, _ in samples)
    if any(not 0 < low <= high <= 1 for low, high in windows):
        raise ValueError("Physical pulse times must stay in(0,1]s")
    if any(a[1] >= b[0] for a, b in zip(windows, windows[1:])):
        raise ValueError("Pulse sample ordering unresolved by timing bounds")
    return windows


def generate_timed(capacitance=0.040, esr=0.5, *, tau=0.003,
                   actual_current=0.0996, noise_bound=0.0001, seed=326,
                   clock_error=0.0008, edge_error=15e-6, sample_error_bound=5e-6,
                   clock_bound=0.001, edge_bound=20e-6, sample_bound=10e-6):
    if not all(math.isfinite(v) for v in (clock_error, edge_error, sample_error_bound)):
        raise ValueError("Finite injected timing errors required")
    if abs(clock_error) > clock_bound or abs(edge_error) > edge_bound or not 0 <= sample_error_bound <= sample_bound:
        raise ValueError("Injected pulse timing error exceeds declared bound")
    physical = generate_filtered(capacitance, esr, tau=tau, actual_current=actual_current,
                                 noise_bound=noise_bound, seed=seed)
    rng = random.Random(seed+1)
    samples = tuple((t*(1+clock_error)+edge_error+rng.uniform(-sample_error_bound, sample_error_bound), v)
                    for t, v in physical.samples)
    result = TimedPulse(replace(physical, samples=samples), clock_bound, edge_bound, sample_bound)
    pulse_windows(result)
    return result


if __name__ == "__main__":
    print(f"CO.1: first physical pulse window={pulse_windows(generate_timed())[0]} s")
