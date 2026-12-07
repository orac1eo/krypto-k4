# Does a short search retain the true observed-letter placement?

This benchmark supplies the correct wheel schedule and enumerates every
legal placement of its observed letter components. Each placement receives
one restart and 400 fourgram-scored proposals. The 16 highest scoring
placements receive three restarts of 10,000 proposals, with the first
restart starting from the screened reading. The exact algorithm and seed
rules are shared with the K4 placement experiment.

Trials 0 and 1 are the first two Carroll development passages. Trial 4 was
selected as the first other-author passage before its recovery result was
known. Its 24,531 legal placements all receive the same screening budget.
True alphabets and texts are used only to evaluate placement rank and
recovery. They do not enter screening or refinement.

| Trial | Legal placements | True placement's screen rank | Retained in top 16 | Correct hidden letters | Complete recovery |
| --- | ---: | ---: | --- | ---: | --- |
| 0 | 185 | 4 | Yes | 73/73 | Yes |
| 1 | 408 | 235 | No | 38/73 | No |
| 4 | 24,531 | 1 | Yes | 68/73 | No |

Trial 0 recovers all 97 letters from the disclosed schedule and public
positions. Trial 1 loses the correct placement during screening. Its best
refined score is −194984, below the true-text score −168903. Enumerating
every placement therefore does not guarantee retention under a short
stochastic search. Refinement within the retained placements cannot
restore the discarded placement.

The other-author trial retains the correct placement at rank one. Its best
refined reading changes five hidden letters and scores −176426, above the
true score −182838. The margin +6412 matches the earlier true-rank score
counterexample. This case survives screening but fails under the ranking
objective. Together the three cases demonstrate complete recovery, loss
at screening, and a feasible wrong reading preferred above truth.

The records retain all 16 refined readings with their alphabet pairs,
screening and refinement seeds, truth, ciphertext and placement rank. A
SHA-256 digest records the ordered list of every screened placement and
score. Full screening readings are reproducible from the script and seeds.

Run `python3 experiments/placement_recovery.py --save-readings data/placement-recovery-readings.json`
for development trials 0 and 1. Run
`python3 experiments/placement_recovery.py --trials 4 --save-readings data/placement-recovery-heldout.json`
for the other-author trial. These are conditional recovery experiments
with the correct schedules supplied.
[Experiment](../experiments/placement_recovery.py)
· [Development readings](../data/placement-recovery-readings.json)
· [Other-author readings](../data/placement-recovery-heldout.json)
