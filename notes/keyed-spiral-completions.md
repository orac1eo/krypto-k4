# Exact completion of the period-26 keyed spiral fits

## Frozen Stage49 scope

Enumerate every completion of all 11,520 Stage48 period-26 survivors:
26^3 per parent, or 202,475,520 setting-specific completions. These are
not asserted to be globally distinct plaintexts. Use the existing frozen
conditional fourgram table and its integer scores, excluding windows
consisting entirely of public clue positions. Retain the global top 100
labelled completions and the best completion for every parent. Do not
modify training data, smoothing or score definitions after inspecting
results. A low language score cannot prove that a cipher family contains
no valid English message.

Use Python for orchestration and verification and a compiled C++17 engine
for enumeration. Precompute score factors according to which of the
three free key slots each four-letter window depends on. Enumerate all
26^3 assignments exactly; no annealing or pruning is used. Independently
re-encrypt and rescore every returned reading in Python. Benchmark the
first 32 saved parents, then the complete frozen input if runtime is
within a few minutes.

Controls use all 12 previously frozen held-out 97-letter windows, with
seed 49013+trial, a random column order, independently random period-26
key and rotating outer conventions. Supply the true column order and
observed key slots. This isolates completion and scoring, not discovery
of the route. Compare a separate planted case against complete Python
brute force, including ties. Report reference-text recovery and whether
an incorrect completion outscores it; do not tune the objective.

## Implementation and verification

Each scored four-letter window depends on a subset of the three free
key slots. Accumulate its scores into the corresponding factor table:
one constant, three unary tables, three pair tables and one triple table.
The native loop sums those eight factors for every assignment. Fixed
letters and fixed windows are handled exactly, including windows that
cross from fixed to variable letters. There is no heuristic search budget.

Tie order is descending integer score, then ascending parent index and
ascending base-26 assignment index. The best-per-parent list uses the
same ascending assignment tie rule. The global list contains labelled
completions, and may in principle contain duplicate plaintexts.

An independent Python brute-force calculation on a planted message checks
all 17,576 assignments and agrees exactly with the native best and top
100, including order and plaintexts. The fixture is encrypted with the
independent literal grid/walker encoder. A second test checks rejection
of an unsupported free dimension. These tests pass in 2.30 seconds and
are skipped if the C++ compiler is unavailable. Production execution
requires a C++17 compiler and fails normally if compilation fails.

## Results

All 202,475,520 setting-specific completions were enumerated. Native
execution took 12.13 seconds; input preparation, enumeration and independent
Python verification together took 25.16 seconds. This timing excludes the
subsequent held-out controls. The initial 32-parent pilot, including first
compilation, took 2.05 seconds. With the binary cached, its measured native
time was 0.086 seconds and total time 0.584 seconds; the full run amortizes
model loading and process overhead.

The highest score is −239,276 in the frozen integer objective. Its
plaintext is

```
CRVDLTYVGJHIDINMQHTOBEASTNORTHEASTHEORDPZPZYQMGJGSJNUHVTGVPJKDIBERLINCLOCKDIVIPXUFGNMDZTNKJPVTCER
```

It comes from Stage48 parent 24, lexicographic column-order index 56,
convention 3. Its numerical key, with ranks encoded as A–Z, is
`CIYQBZRQHYINDGVMORZSWJKYBU`. The global top 100 contain 100 distinct
plaintexts, with scores from −239,276 to −244,841. Every saved best-per-parent
and top-100 reading passes independent scoring, all 24 clues and exact
re-encryption. None of these checks makes the highest-scoring text a
solution: re-encryption follows from membership in the fitted family.
The top text does not present a coherent English reading. The score is
not a proof that no valid message occurs elsewhere in this finite family.

All 12 frozen held-out plants recover their complete 97-letter reference
text as the best-scoring completion. These controls supply the true route
and observed key slots: 85 plaintext letters are thereby fixed before
search, and only 12 letters depend on the three unknown slots. This is a
conditional completion benchmark, not recovery of the full mechanism.
The texts were previously used in research diagnostics, so these are not
new unseen samples. No objective parameter was adjusted in this stage.

[data/keyed-spiral-completions.json](../data/keyed-spiral-completions.json)
contains all 11,520 parent winners, the global top 100, the 12 controls,
and hashes of the input survivor artifact and frozen fourgram counts.
Parent metadata maps every result back to its column order and convention.

```
python3 experiments/keyed_spiral_completions.py --limit 32
python3 experiments/keyed_spiral_completions.py --controls --save-results data/keyed-spiral-completions.json
python3 -m unittest discover -s experiments -p test_keyed_spiral_completions.py
```
