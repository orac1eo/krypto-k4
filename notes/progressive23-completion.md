# Exact completion of the length-23 progressive family

Stage 73 maximizes the unchanged fourgram objective for every one of the
80 length-23 alphabet/drift parents in Stage 72. Each parent has six free
primer values at zero-based phases 11–16. The implicit space contains
**24,713,262,080 labelled complete keys**. No parent or drift label is removed.
The independent Stage 72 census audit verifies the complete parent scope.

The best score is **−235934**, at drift 8, plaintext alphabet ID 22,407 and
ciphertext alphabet ID 59,848. Its free-value assignment index is 20,568,307.
The reading is:

```
CHKEEAXFPJQHKZKXBZIOYEASTNORTHEASTOAGREETXTPGLNBVGZMXTYBEDHISRIBERLINCLOCKZDRWWWIIWXYBQTDLZLEDAMB
```

This is not a credible plaintext. The representative catalogue recipes are
`EMPTIES / A-Z / reversed` and `SCRUBBED / A-Z / forward`. Those names identify
entries in the frozen catalogue, not historical evidence.

## Reduction to the audited exact optimizer

For each labelled parent, construct a corrected ciphertext symbol at every
position i, with i starting from zero:

```
C'_i = cipher_alphabet[(rank_C(C_i) - d*floor(i/23)) mod 26].
```

The progressive equation then becomes the ordinary periodic equation
rank_C(C'_i) = rank_P(P_i) + key[i mod 23]. This transformation changes neither
the plaintext nor its score. The wrapper checks that original-progressive
and corrected-periodic equations force identical primer values.

The existing Stage 55 engine receives this corrected ciphertext and the
original clue positions. Its four-letter factors have at most four
consecutive free variables. A max-sum dynamic program retaining the previous
three values therefore gives an exact optimum over all six free variables.
The Stage 55 source is unchanged. It independently verifies each optimum
against the corrected ciphertext and the Python scorer.

A separate advancing phase/cycle encoder then re-encrypts every optimum
under the **original progressive equation and original ciphertext**. All
published observations are checked again. Matching groups are regenerated
and compared with every saved Stage 72 membership hash before optimization.

## Work and results

| Measurement | Result |
|---|---:|
| Labelled parents optimized | 80 |
| Implicit complete keys | 24,713,262,080 |
| Actual DP transitions | 111,136,480 |
| Actual fourgram factor lookups | 450,398,080 |
| Maximum states per DP layer | 17,576 |
| Distinct retained optimum readings | 40 |
| Native optimization time | 31.077508 s |
| Elapsed time before controls | 46.721990 s |
| Total elapsed time including controls | 48.432208 s |

The factor lookups and transitions are actual work counts, not claims of
brute-force evaluation of every key. Timings were measured under concurrent
host load. All 80 optima retain complete alphabets, primers, readings,
assignment indices, scores and optimizer counters.

Every result links its simultaneous-alphabet-reversal mate, whose drift is
−d modulo 26. The wrapper verifies equal optimum scores and re-encrypts the
original optimum using the negated full primer in that mate. It records the
mapped assignment even if the mate's deterministic choice among tied optima
were different. In this run all chosen mate readings coincide, producing
40 distinct readings.

Each result also links the same-alphabet parent at drift d+13. Those parents
share clue-compatible memberships but need not share complete plaintexts or
optimum scores. They are optimized independently.

## Controls and verification

Three declared reused English windows are independently encrypted with
catalogue alphabets, random 23-entry primers and drifts 1, 13 and 25. The
exact optimizer recovers all three full 97-letter readings. These are
conditional controls with known alphabets; the clues force 17 primer entries
and therefore already determine 73 plaintext positions. They do not measure
blind alphabet discovery or recovery on previously unused passages.

A separate test fixes four of the six free entries in one planted case,
literally enumerates all 676 remaining value pairs under the original
progressive equation, and compares the optimum score, assignment tie and
reading with the corrected-ciphertext DP result. Another test checks every
saved parent, its score, original re-encryption, mate links and the planted
control results.

An independent audit reconstructs and reoptimizes every corrected parent,
then checks all original progressive equations and literal scores. A separate
Python factor-DP implementation also confirms the highest- and lowest-scoring
retained parents, including their preferred assignments.

The artifact binds the Stage 72 census, new wrapper, unchanged native engine,
scoring counts and control-window hashes. This establishes the exact optimum
of a fixed heuristic over the stated family; it is not a proof that meaningful
text is absent or that K4 uses this model. No length-24 completion is run.

```
python3 experiments/progressive23_completion.py --save-results data/progressive23-completion.json
python3 -m unittest discover -s experiments -p test_progressive23_completion.py
```

[Correction and original-equation verification](../experiments/progressive23_completion.py) ·
[Independent reduced brute-force test](../experiments/test_progressive23_completion.py) ·
[All parent optima and controls](../data/progressive23-completion.json) ·
[Preceding catalogue census](progressive-long-catalogue.md)
