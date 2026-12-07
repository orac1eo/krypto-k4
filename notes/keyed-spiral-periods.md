# Period sensitivity of the keyed spiral construction

## Frozen scope and preflight

Stage48 retains the Stage47 source-derived width-12 spiral and all 8!
downward width-8 column orders. A single arbitrary key shifts before both
routes. Test every period 1–26 and all eight independent outer-alphabet
and sign conventions: 8,386,560 labelled settings. Periods 8, 9 and 10
are identified before the search as the lengths of ABSCISSA, CLEPSYDRA
and PALIMPSEST; period 9 repeats the primary Stage47 arm as a check.

Each known plaintext position fixes its key phase independently of the
route. Thus all per-period ranks can be calculated before looking at
ciphertext values. Periods 1–13 have joint rank equal to the period. For
periods 14–26 the joint ranks are 13,15,16,17,17,15,13,13,15,17,19,21,23;
the corresponding free full-key slots are 1,0,0,0,1,4,7,8,7,6,5,4,3.
The first-fragment rank is min(period,13). Hence the first fragment is
saturated for every period at least 13; the joint system is never fully
saturated, but period 26 imposes only one equality on 24 observed shifts.
Many long-period fits would therefore be expected without useful evidence
for this cipher family.

Run a fixed first-128-order timing pilot, then the entire declared family.
Check same-phase equality directly, avoiding graph elimination. Retain
per-period counts, conditional prediction strength, a digest of every
outcome and every fitting key mask/forced plaintext mask. Enumerate all
completions only when at most two key slots are free. Otherwise report
exact completion counts without arbitrary English completion. No language
score enters selection. Column directions, widths, spiral geometry and
operation order remain fixed from Stage47.

## Exact constraints and artifact format

For each route, the 24 required shifts are ciphertext ranks at the routed
locations plus the chosen signed plaintext ranks. Every repeated key phase
requires equality with its first occurrence. These equations are both
necessary and sufficient. The full-key image rank is the period because
all phases occur among 97 positions. Its conditional image size is exactly
26 raised to the number of unobserved phases.

The result records each fitting order by its zero-based index in the
lexicographic permutation list, period and convention. Key masks encode
numerical ranks 0–25 as A–Z, independently of the plaintext/ciphertext
alphabet names; `?` means an unobserved phase. Forced plaintext masks are
actual letters. Every enumerated full reading is re-encrypted exactly.
No arbitrary values are assigned to unobserved phases when the remaining
space is too large for the declared exhaustive completion rule.

The outcome digest covers one byte per setting: bit 0 means first-fragment
fit, bit 1 joint fit, bit 2 an individually predicted holdout contradiction.
Settings are ordered lexicographically by column permutation, then periods
1–26, then the eight existing `CONVENTIONS`. This gives exactly 8,386,560
bytes in the full digest stream; timings and JSON formatting are excluded.

Three focused tests compare the equality method with the independent
phase graph over eight complete column orders and every period/convention;
plant independent literal two-layer encodings for periods 8,9,10,14,18,26
under all conventions; and verify the preflight ranks and constraint
counts. Plants include complete enumeration of one free key slot and
explicit non-enumeration of three free slots. All pass in 0.61 seconds.

## Results

The full scan took 74.62 seconds. Every period through 25 is excluded.
Only period 26 fits, with 11,520 surviving labelled settings out of
322,560. Each survivor leaves three free slots and exactly 17,576 full
shift sequences. Each mask fixes 85 plaintext letters and leaves 12
unknown; these are conditional predictions of the fitted model, not
verified plaintext. None is eligible for the prespecified at-most-two-slot
completion enumeration, so no full recovery is claimed.

| Period | First-fragment fits | Joint fits |
| --- | ---: | ---: |
| 1–9, each | 0 | 0 |
| 10 | 12 | 0 |
| 11 | 408 | 0 |
| 12 | 10,800 | 0 |
| 13–25, each | 322,560 | 0 |
| 26 | 322,560 | 11,520 |

Every nonzero first-fragment fit that is rejected has an individually
contradicted held-out prediction; there are no joint-only rejections in
this scan. The source-related periods 8 and 9 fail the first fragment;
all 12 first-fragment fits at period 10 fail on the second fragment.
Period 9 reproduces Stage47's primary-arm exclusion.

The only period-26 equality links plaintext positions 22 and 74, separated
by two periods. The entire first fragment is unconstrained at this period,
and only one second-fragment letter can be predicted from it. Its many
fits reflect weak constraints, despite joint rank 23 being formally below
saturation. The surviving fraction is 1/28; this descriptive count is not
a statistical significance calculation because routes and conventions
are dependent. The scan provides a strong finite exclusion for shorter
keys and no affirmative evidence for the period-26 mechanism.

The fixed-128-order pilot took 0.158 seconds and retained 72 period-26
settings. The full outcome SHA256 is
`d98d644df31a0a0d7435b578eb87e738d01dae6da081fe75b068a8cad08ec1ab`.
[data/keyed-spiral-periods.json](../data/keyed-spiral-periods.json) preserves
every survivor and all preflight ranks. A separate independent census of
period 26, using literal spiral coordinates and closed-form column chunk
positions, reproduces all 11,520 fits and their convention counts.

```
python3 experiments/keyed_spiral_periods.py --limit 128
python3 experiments/keyed_spiral_periods.py --save-results data/keyed-spiral-periods.json
python3 -m unittest discover -s experiments -p test_keyed_spiral_periods.py
```
