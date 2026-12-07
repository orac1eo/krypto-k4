# Tenfold native budgets and lexical reranking

The two Stage 23 development plants receive three restarts of 30,000
proposals at every legal observed-letter placement. Seeds, schedules and
initial placements are unchanged. Trial 0 covers 185 placements and trial
1 covers 408. Each native job retains its highest fourgram-scoring reading.
The lexical model then ranks all returned readings. It has no influence
on the annealing proposals or the choice of one reading per placement.

| Trial | True placement rank | Best fourgram reading correct hidden letters | Truth among returned readings | Lexical top exact |
| --- | ---: | ---: | --- | --- |
| 0 | 1 | 73/73 | Yes | Yes |
| 1 | 1 | 71/73 | No | No |

Trial 0 again recovers all 97 letters. Trial 1 improves from 51 to 71
correct hidden letters, and the true placement moves from rank two to
rank one. Its retained reading interchanges K and V at positions 80 and 90.
The resulting fourgram score −168014 exceeds the true score −168903 by
889. Thus a feasible incorrect reading again outranks truth under the
search objective.

Lexical reranking selects this same near-complete reading for trial 1.
Its lexical log probability is −200.533, below the true text's −189.758.
The correct text is absent from the 408 returned candidates. Reranking
cannot select a reading that candidate generation has discarded or never
visited. This experiment does not establish whether the annealer visited
the true text before retaining its higher fourgram-scoring alternative.
Keeping multiple readings within each placement is a concrete next test.

Native batch times, including Python verification, were approximately
10.69 and 21.00 seconds with a cached executable. These are development
plants with correct schedules supplied. They provide evidence about
search-budget sensitivity and candidate retention, without estimating
blind K4 recovery probability.

Run `python3 experiments/native_placement_deeper.py --save-readings data/native-placement-deeper.json`.
The artifact retains every placement's final reading and alphabet keys,
its fourgram and lexical scores, the true-placement result, and the top
lexical candidates. Stage 23's default benchmark and recorded artifact
retain their original 3,000-proposal budget.
[Experiment](../experiments/native_placement_deeper.py)
· [All retained readings](../data/native-placement-deeper.json)
