# Native fixed-placement alphabet search

The placement experiments repeatedly decode and score a 97-letter text
for each proposed swap. A C++ kernel now performs that inner search while
Python builds constraints, supplies the trained score table and verifies
every returned result. This enables every legal placement in a small
benchmark to receive the full budget without a screening cutoff.

## Algorithm and reproducibility

The kernel uses the same fixed-placement neighborhood as the Python
optimizer. It swaps two unobserved letters in one alphabet, keeping all
observed ranks fixed. Each restart shuffles the free letters, except that
an optional warm start retains the supplied assignment for the first
restart. The acceptance temperature decreases from 3,000 toward 60 over
the proposal budget. The best visited assignment is retained. Fourgram
weights and the set of scored windows are supplied by Python, including
its exact integer rounding.

The native random generator is `std::mt19937_64`. Its sampling and shuffle
operations differ from Python's generator, so a shared numerical seed
identifies different stochastic trajectories. Native runs are repeatable
with the recorded compiler and standard library. The benchmark used
GCC 13.3.0 and its C++ standard library. Cross-library shuffle behavior is
not a promised reproducibility boundary.

The wrapper compiles with `g++ -O3 -std=c++17` into a temporary cache keyed
by the source hash. It sends one fourgram table and a batch of jobs through
standard input. No compiled binary is stored in the repository. Each result
is independently checked in Python for its fourgram score, all public
plaintext letters, every ciphertext letter and unchanged observed ranks.

## Matched-budget timing

One saved Carroll trial with its first feasible placement received three
restarts of 30,000 proposals in each implementation. The Python search took
4.901 seconds. The native batch took 0.248 seconds including weight
serialization, process startup and Python verification, approximately
19.8 times faster on this machine. Compilation took 3.509 seconds and is
reported separately. Both runs happened to return score −193.638, despite
their different random trajectories. This is one timing measurement and
is not a statistical speed or recovery guarantee.

The native batch API is `run_jobs(jobs, restarts=3, proposals=3000,
warm_start=False)`. Each job supplies `ciphertext`, `cribs`, `setting`,
`alphabets` and an unsigned 64-bit `seed`. The setting has the established
(q,r,a,b,d) order. Zero proposals are supported for exact score and
warm-start verification. Run the planted all-placement experiment with
`python3 experiments/native_placement_recovery.py`.

The two planted trials covered all 185 and 408 legal placements at three
restarts of 3,000 proposals per placement. Trial 0 was recovered exactly.
Trial 1's true placement ranked second, so the earlier screening failure
was removed, but the best returned reading recovered 51 of 73 hidden
letters. Its score remained below the true text's score. The full budget
still leaves an optimization gap.
[Planted experiment](native-placement-recovery.md)

[Native kernel](../experiments/wheel_anneal.cpp) ·
[Verified Python wrapper](../experiments/native_wheel_search.py) ·
[Independent tests](../experiments/test_native_wheel_search.py)
