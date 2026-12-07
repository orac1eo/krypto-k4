# Equal native budgets across every planted placement

The native engine permits a full three-restart, 3,000-proposal search on
every legal observed-letter placement of the first two development plants.
Trial 0 has 185 placements and trial 1 has 408. Every placement receives the
same budget, using seed 23013 plus its index in the sorted placement list.
The correct wheel schedule is supplied. Truth is used only for evaluation.

| Trial | Placements | True placement's final rank | Correct hidden letters in best reading | Complete recovery | Best score | True score |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| 0 | 185 | 1 | 73/73 | Yes | −156322 | −156322 |
| 1 | 408 | 2 | 51/73 | No | −190551 | −168903 |

Trial 1's true placement receives the full budget and finishes second,
with 48/73 hidden letters correct and score −193391. Its feasible true text
scores higher. The remaining failure therefore includes incomplete search
inside the correct placement. Stage 22 discarded this placement after its
short screen. Equal budgets remove that particular elimination step.

Batch wall times were approximately 2.00 and 3.23 seconds, including Python
serialization and result verification with the compiler cache already
populated. Each reading is independently rescored and re-encrypted in
Python. The native and Python implementations use different random number
generators, so equal seeds do not describe matching stochastic trajectories.
These results use two development passages and disclosed schedules.

Run `python3 experiments/native_placement_recovery.py --save-readings data/native-placement-recovery.json`.
The compact artifact retains the top 16 results with keys and seeds, true
placement rank, source texts and a digest of every placement's score. A
zero-proposal warm-start test compares native and Python scores on the
same complete state. A seeded batch test checks repeatability, all public
letters and full ciphertext reproduction.
[Benchmark](../experiments/native_placement_recovery.py)
· [Results](../data/native-placement-recovery.json)
· [Tests](../experiments/test_native_wheel_search.py)
