# Progressive primers in the keyword alphabet catalogue

Stage 67 tests the progressive-primer model against the frozen catalogue of
77,744 alphabets. The approved census scope was primer lengths 1–18 and all
26 individual drift values, starting with length five. A timing gate permits
the remaining periods only if the first period predicts at most 120 seconds.

The completed length-five census has **zero matching alphabet pairs for every
drift from 0 through 25**. Stage 64's arbitrary-alphabet minimum of five is
therefore excluded within this particular keyword catalogue. This is not an
exclusion for arbitrary alphabets or longer progressive primers.

The native join took 3.151 seconds; per-period serialization, parsing and
joining took 10.001 seconds. Initial catalogue and observed-rank preparation
occurred before that timer. The prescribed 18-period projection was 180.012
seconds, exceeding the gate. No other period was launched. The saved artifact
explicitly records `complete: false`; it is a complete length-five census,
not a complete census of the originally proposed 18 lengths.

## Exact join

For observations i and j in the same primer phase, define signatures from
rank differences relative to the first observed position in that phase.
The required equality is

```
rank_C(C_j) - rank_C(C_i)
  = rank_P(P_j) - rank_P(P_i) + d * (floor(j/p) - floor(i/p)) mod 26,
```

with zero-based positions in this equation. Group plaintext and ciphertext
alphabets by their signatures. For each drift, translate every plaintext
signature by its drift vector and perform an exact ciphertext-signature
lookup. Matching group products count all labelled alphabet pairs without
materializing those pairs. Members retain catalogue order; canonical JSON
membership hashes make every nonempty group reproducible.

The API requires strictly increasing, in-range crib positions, matching the
saved K4 fixture. Unsorted inputs are rejected before native execution.
The ordinary-period conflict shortcut is deliberately absent. Repeated
plaintext at the same primer phase can correspond to different ciphertext
letters when the progressive drift changes the shift. No unit-scaling or
reversal quotient is used: all 26 drift labels are checked independently.

Every surviving period/drift row would retain a complete witness with free
primer entries set to zero, followed by full ciphertext re-encryption and
clue verification. Such a witness is a feasibility example, not a language
optimization. This length-five census has no surviving rows. Its drift-zero
count also agrees with the independent Stage 54 periodic census.

## Verification

The clean three-test suite passes, including twelve full-catalogue planted
cases at primer lengths 5, 7 and 18 with drifts 0, 1, 13 and 25, literal
Cartesian comparisons on small catalogues, and a same-phase conflict that
progression explains. The added unsorted-input rejection test passes
separately. An independent audit using adjacent-phase differences, rather
than first-reference differences, reproduces all 26 zero counts at length
five over the full catalogue.

## Scope and next engineering step

Repeated textual serialization and parsing account for much of the projected
cost. A future multi-period native invocation could share the prepared rank
arrays and input parse. That is a separate optimization and timing decision;
it was not used to reinterpret the failed gate or silently extend this run.
The live Stage 61 search and its source-bound checkpoints were not modified.

```
python3 experiments/progressive_catalogue.py --save-results data/progressive-catalogue.json
python3 -m unittest discover -s experiments -p test_progressive_catalogue.py
```

[Native join](../experiments/progressive_catalogue.cpp) ·
[Preparation and witness verification](../experiments/progressive_catalogue.py) ·
[Planted and literal comparison tests](../experiments/test_progressive_catalogue.py) ·
[Partial-scope census artifact](../data/progressive-catalogue.json)
