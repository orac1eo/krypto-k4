# Recovery under the fourgram objective

Stage 19 rescored previously generated candidates. This experiment instead
optimizes the fourgram score directly. It uses twelve planted natural
English passages, each with independent shuffled plaintext and ciphertext
alphabets. The correct wheel settings are supplied. Each arm receives three
restarts and 3,000 proposals per restart, matching Stage 16. Trial t uses
seed 160130+t and setting (3+t, 7+t, 5, 7, 9).

The four Carroll passages motivated the scoring change and serve as the
development group. The eight Edgeworth and Whitman passages are separate
from that diagnostic and from language-model training. They have appeared
in earlier repository controls. The model's smoothing and search budget
were fixed before this recovery run.

| Group | Supplied observed ranks | Complete recoveries | Correct hidden letters | Incorrect reading scores above truth |
| --- | --- | ---: | ---: | ---: |
| Development, four passages | True ranks | 2/4 | 270/292 | 1/4 |
| Development, four passages | First feasible packing | 0/4 | 83/292 | 0/4 |
| Other authors, eight passages | True ranks | 3/8 | 547/584 | 3/8 |
| Other authors, eight passages | First feasible packing | 0/8 | 137/584 | 0/8 |

The matched development comparison improves from zero complete recoveries
under trigrams to two under fourgrams. The true-rank arm also recovers three
other-author passages. However, four incorrect readings score strictly
above their feasible true plaintexts. Their returned-minus-true margins
are +526, +6412, +614 and +1083 at trials 3, 4, 7 and 10. Direct optimization
has exposed errors that rescoring an earlier candidate set did not reveal.
For those trials, maximizing this fourgram objective cannot recover truth.

The first-packing arm fixes incorrect observed-letter placements in many
cases. Its failure to recover any passage reinforces the need to search
those placements jointly. A low score from that arm cannot exclude the
correct wheel settings. All 24 returned readings satisfy the clues and
re-encrypt to the planted ciphertext, and an independent full score
calculation verifies the optimizer's reported value.

Run `python3 experiments/fourgram_recovery.py --save-readings data/fourgram-recovery-readings.json`.
The artifact contains both arms' exact readings, initial and final alphabets,
true text, cipher, settings, clues, seeds and proposal budgets. These are
conditional recovery results with settings disclosed. They do not measure
blind recovery of the wheel schedule or performance on K4.
[Experiment](../experiments/fourgram_recovery.py)
· [Recorded readings](../data/fourgram-recovery-readings.json)
