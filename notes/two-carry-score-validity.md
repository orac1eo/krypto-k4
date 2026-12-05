# When the language score prefers an incorrect reading

The Stage 16 conditional recovery experiment supplied the correct wheel
schedule and the true ranks of every letter appearing in the clue pairs.
The actual plaintext is therefore inside the allowed search space. An
audit reran the same four trials with the same seeds and proposal budgets,
then independently recomputed the score of both the returned reading and
the true text. Both use exactly the same 75 trigrams touching at least one
unrevealed position. Scores below retain the model's integer scale.

| Trial | Correct hidden letters | Returned score | True score | Returned minus true |
| --- | ---: | ---: | ---: | ---: |
| 0 | 64/73 | −178588 | −182325 | +3737 |
| 1 | 50/73 | −193045 | −179268 | −13777 |
| 2 | 66/73 | −165701 | −171629 | +5928 |
| 3 | 71/73 | −155152 | −156308 | +1156 |

Every returned reading differs from the true text, satisfies all clues,
and re-encrypts to the planted ciphertext. In trials 0, 2 and 3, a feasible
incorrect reading scores strictly above the true plaintext. Consequently,
a global maximizer of this exact trigram objective cannot return the
true plaintext on those three instances. Increasing optimization quality
alone cannot fix that ranking error. Trial 1 still exhibits optimization
failure because its returned score remains below the feasible truth.

The first-packing arm remains below truth in all four trials. Stage 17's
component-moving searches also remain below truth at both tested budgets.
Those observations and this audit identify two distinct obstacles that
can coexist. A search can fail to reach high-scoring states, and its objective
can reward incorrect states above the true text. The four selected passages give evidence about
this benchmark, without estimating how frequently either obstacle occurs
on other texts or on K4.

The next scoring experiment should compare longer contextual evidence on
held-out plants and explicitly count how often truth loses to a feasible
incorrect reading. Any revised score needs evaluation outside the passages
used to select it. Ciphertext reproduction and crib agreement remain
necessary checks, but they cannot distinguish these constructed readings.

Run `python3 experiments/two_carry_controls.py`. The added fields report
true score, score difference and number of scored windows. The audit
asserts that a fresh direct calculation equals the optimizer's reported
score for each reading. The encryption procedure, search budgets and seeds
are unchanged. [Reproducible audit](../experiments/two_carry_controls.py)

The exact diagnostic readings, encryption settings, alphabet pairs, seeds
and scored positions are retained in
[`two-carry-control-readings.json`](../data/two-carry-control-readings.json).
Regenerate them with
`python3 experiments/two_carry_controls.py --save-readings data/two-carry-control-readings.json`.
