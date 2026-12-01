# Recovery at K4 length

Can a search identify its own correct answer with only 24 known letters in
a 97-letter message? We tested recovery against fixed reference answers, then
supplied the same published clues to the search on K4 itself.

## A solved CTF puzzle

PK1 provides 192 ciphertext letters and a published construction. From each
of its 96 possible 97-letter windows, the evaluator disclosed plaintext at
positions 22–34 and 64–74. The first span determined candidate periodic keys;
the second rejected wrong predictions. The solver searched both alphabet
orders independently on each side, both shift formulas, and periods from 1
through the fitting span's length. It had no access to the reference key.
The evaluator checked the published decryption against the previously
recorded SHA-256 digest before scoring. [PK1 source and solution](ctf.md)

In all 96 windows a single parameter set survived. Each recovered the
phase-adjusted key and all 73 withheld letters. Switching the two spans also
gave 96 exact predictions. Restricting the search to the ordinary alphabet
or shuffling the input produced no predictions. Changing ciphertext position
50, between the two spans, retained the correct periodic key in every
window and corrupted exactly one predicted letter in each.

These are regressions against one published solution. Adjacent windows share
96 letters. We chose the solver family with prior knowledge of the puzzle;
the result does not measure discovery of a previously unknown family.
[Recovery experiment](../experiments/pk1_recovery.py)

## A known mechanism hidden among alternatives

For each of 44 routes, two layer orders and two key lengths (8 and 10), we
constructed one message of 97 letters. We drew a window from K3, replaced
the two spans with K4's known letters, and encrypted under a sampled key,
alphabet pair and sign. Seed 20261203 fixes the draws. The solver receives
only ciphertext, indexed cribs and the 1,408-model catalogue. No language
score breaks ties. A unique answer specifies a permutation and a complete
letter substitution at each position; equal functions under different
parameter labels count once. Eight clean recoveries had such aliases.

| Synthetic clues and input | Correct full map and plaintext | Unique but wrong plaintext | Ambiguous |
| --- | ---: | ---: | ---: |
| Published spans, clean input | 140 | 0 | 36 |
| Also reveal position 21 | 150 | 0 | 26 |
| Also reveal a minimum seven-position supplement | 176 | 0 | 0 |
| Published spans, one off-crib local key change | 0 | 140 | 36 |

The fourth row uses the same plaintexts and baseline keys as the first. It
changes only the shift applied to plaintext position 1, making the true
transformation differ there. Every unique return decoded positions 2–97
correctly and got position 1 wrong. Declaring the 97-letter answer correct
solely because it uniquely fits both cribs would fail on all 140 returns.

The clean ambiguities have an exact explanation that uses no letter values.
A phase of a repeating key that is absent from both spans is free. All 88
shift-before-route layouts cover every phase. Of the 88 route-before-shift
layouts, 52 do. These 140 fully covered layouts coincide with the unique
recoveries on this batch. Full coverage is necessary to identify the whole
map under a free key; it does not guarantee that competing maps disagree on
the cribs for every possible message.

We chose the extra clues by geometry alone. Positions 21, 79 and 83 tie
for the largest number of completely covered layouts after adding a single
clue (150). To cover every layout, each missing phase must contain at least
one extra position. Exact search finds that six cannot suffice; 10, 13,
35, 49, 50, 96 and 97 suffice. These are positions in a simulated intervention.
No plaintext values at these seven positions have been added to the K4 data.
[Coverage calculation](../experiments/crib_coverage.py) ·
[Planted trials](../experiments/crib_benchmark.py)

## Interpretation on K4

The same solver, given actual K4 and only its published clues, finds zero
consistent parameter sets. In this catalogue a missing phase by itself
would leave a fitting key incomplete and yield ambiguity; it cannot explain
zero fits. At least one assumption about the route, shift rule, period,
alignment or exactness would have to change. Separate omitted-generator
controls show that the solver also returns no fit on plaintext autokeys and
period-11 keys, so its abstention does not identify the missing mechanism.
[Control results and null bounds](stage3-design.md)
