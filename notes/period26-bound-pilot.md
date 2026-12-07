# Period-26 completion with admissible fourgram bounds

Stage 57 evaluates a bounded engineering pilot for the remaining period-26
family in [the exact alphabet census](periodic-keyword-alphabets.md).
The complete family has 265,330,418 labelled alphabet pairs, each with three
unobserved numerical key values at zero-based phases 8, 9 and 10. The total
is 4,663,447,426,768 complete labelled keys. This stage does not claim to
search that complete family.

## Frozen pilot

The pilot traverses exactly the first 100,000 pair labels in the Stage 54
matching-group order, with plaintext members outside ciphertext members in
each Cartesian product. It does not remove simultaneous-reversal aliases.
The first group alone contains 253,152 pairs, so this prefix lies entirely
inside one rank-difference group. Its throughput and pruning fraction are
not representative estimates for all groups.

The objective is unchanged: sum the integer weights from
`fourgram_model.fourgram_table` over four-letter windows, excluding windows
entirely covered by the published plaintext clues. There are 76 scored
windows. All input hashes and all group membership hashes are checked
against the Stage 54 census before the native engine starts.

The first pair is completed exactly to obtain a valid incumbent. Later
pairs are completed only if their upper bound is strictly greater than that
incumbent. Global ties prefer the earlier pair in the frozen traversal;
within a pair, the smallest base-26 assignment index wins. Therefore pruning
an equal upper bound cannot discard the preferred tied answer.

## Bound and exact completion

For each four-letter pattern with some letters fixed, precompute the maximum
fourgram weight over arbitrary values of its wildcard letters. The native
table uses radix 27, with digit 26 denoting a wildcard. Enumerating all 26^4
letter tuples and all sixteen wildcard masks constructs every maximum.

A parent fixes 85 plaintext letters. The remaining twelve positions share
three numerical key values. Replace those positions by wildcards in each
scored window and sum the precomputed maxima. Every actual completion is
bounded by each window maximum, hence by their sum. The relaxation permits
incompatible choices between windows; it cannot underestimate a valid key's
score. No partial-sum early termination or assumption about weight signs
is used.

For surviving parents, construct factors for each consecutive subset of
the three key variables and add all windows sharing that subset. Evaluate
the resulting factor sum at all 17,576 assignments. This is exact enumeration
of a small factored objective, with 146,276 fourgram-table lookups per
completed parent. The assignment loop visits indices in ascending order.
The incumbent trace retains every strict score improvement.

## Verification

Three focused tests compare four declared parents against the independently
implemented Stage 55 factor engine; directly enumerate each wildcard-window
maximum; check all-zero scoring ties across two labelled pairs; and compare
three seeded, literally encrypted random-text controls with the Stage 55
engine. The arbitrary control plaintexts test cipher handling and exact
optimization, not English recovery. The native engine also asserts that no
exact parent optimum exceeds its bound. Every retained improvement is
re-encrypted and rescored independently in Python.

## Pilot result

The pilot visited all 100,000 declared labels and pruned only 256 (0.256%).
It completed 99,744 parents exactly. The implicit covered space is
1,757,600,000 complete key labels; the engine actually evaluated
1,753,100,544 factored assignment sums and made 14,590,153,344 fourgram
lookups. Bound evaluation used 7,600,000 scored-window lookups. These counts
include the first exact parent and are not claims of brute-force decoding
at every complete key.

Native time was 135.299 seconds: 0.643 seconds for parent decoding and bound
sums, 134.603 seconds for exact completions, and 0.021 seconds for wildcard
table construction. Python preparation and verification brought elapsed
time to 136.769 seconds. Per completed parent, exact work averaged about
1.35 milliseconds. The bound is cheap, but nearly all parents survive it.

The initial valid incumbent was −263621. Twelve strict improvements ended
at −238603, at traversal ordinal 26,221 (zero-based), plaintext alphabet ID
7,760, ciphertext alphabet ID 12,286, and assignment index 5,636. The
representative catalogue recipes are `BORE / KRYPTOS / forward` and
`CLIFF / KRYPTOS / forward`. The resulting text is:

```
JTPBAHVPTSOSAYKSGUKCBEASTNORTHEASTOBEILYFOURPRRZYHNJDVWSJJUZDUMBERLINCLOCKYMXEPNCFHMBFVGVRSJADDEW
```

This is not a credible plaintext. The calculation certifies only the fixed
fourgram maximum within the declared prefix, not absence of meaningful text
in the family. Applying the measured prefix rate to all 265,330,418 pairs
would take about 358,989 seconds, or 99.7 hours on one core. This is a
same-rate scenario, not a statistical forecast: the remaining 24 groups
have not been benchmarked and later incumbents may change pruning.
No complete-family scan was launched. The weak pruning supports improving
the bound or exact evaluator before spending that budget.

## Scaling and checkpoints

A complete run would need durable checkpoints containing the next traversal
ordinal (or group, plaintext offset and ciphertext offset), incumbent pair,
assignment, score, cumulative counters, and frozen input and executable
hashes. Append-only improvement records and atomic checkpoint replacement
would permit restart without changing tie order. Separate disjoint ranges
could use any validated incumbent score for pruning, but their final merge
must compare score, global pair ordinal and assignment. A tied bound can be
pruned only when the range cannot precede the incumbent's global ordinal.

The pilot deliberately enforces a 100,000-pair limit in Python. A full run
requires a separate reviewed scope and forecast; the pilot artifact cannot
serve as a certificate for the unvisited labels. Stronger bounds could sum
all windows sharing a key-variable subset before maximizing, preserving
some cross-window consistency. Their cost and additional pruning must be
measured before expanding the scan.

## Reproduction

```
python3 experiments/period26_bound.py --save-results data/period26-bound-pilot.json
python3 -m unittest discover -s experiments -p test_period26_bound.py
```

[Native engine](../experiments/period26_bound.cpp) ·
[Preparation and verification](../experiments/period26_bound.py) ·
[Tests](../experiments/test_period26_bound.py) ·
[Pilot results](../data/period26-bound-pilot.json)
