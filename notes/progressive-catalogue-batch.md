# Shared-input census of progressive keyword alphabets

Stage 68 completes the frozen catalogue census for primer lengths 1–18 and
all 26 drift values. **No catalogue pair is feasible at lengths 1–16. The
minimum feasible length is 17**, with 12 labelled alphabet/drift pairs.
Length 18 has 276 labelled pairs. This is a boundary within the fixed
77,744-alphabet catalogue, not an arbitrary-alphabet exclusion or a claim
about the intended K4 construction.

The model, signature equation, independent plaintext/ciphertext alphabets,
clues and catalogue are identical to Stage 67. Every drift is checked
individually; neither unit scaling nor reversal is used to remove labels.
The ordinary-period conflict shortcut remains absent.

## Shared preparation and new timing gate

Stage 67's artifact remains a completed length-five census with a failed
projection gate. This stage changes the execution structure rather than
relaxing that gate. One native process loads the observed rank arrays once,
then accepts primer-length requests while keeping those arrays in memory.
No repeated Python serialization or native rank-input parsing is required.
The native signature index is rebuilt separately for each primer length.

The new run budget is 120 seconds, starting before catalogue and rank
preparation; cached compilation is outside that budget. Request lengths 5
and 6 first. After both complete, forecast total elapsed time as the pilot's
elapsed time plus sixteen times their mean native per-period join time.
Continue only when that forecast is at most 120 seconds. The reader also
checks the remaining wall-time budget while receiving each result; if it
expires, the child is killed and only complete period records are retained.
Initial input preparation and writes are not independently interruptible,
so this is not a hard operating-system deadline for every setup operation.

In the final source-bound run, shared preparation took 8.865586 seconds,
the two-period pilot finished at 11.715708 seconds, and its forecast was
34.243228 seconds. All eighteen periods finished in 29.974213 seconds.
The input contains 9,728,666 bytes, serialized and transmitted once. These
are measurements under changing host load, not stable hardware guarantees.

## Exact surviving scope

| Primer length | Drift | Alphabet pairs | Free primer slots | Complete labelled keys |
|---|---|---:|---|---:|
| 1–16 | Every drift | 0 | — | 0 |
| 17 | 10, 16 | 5 each | None | 10 total |
| 17 | 11, 15 | 1 each | None | 2 total |
| 18 | 1, 12, 14, 25 | 60 each | Slot 2 | 6,240 total |
| 18 | 4, 9, 17, 22 | 8 each | Slot 2 | 832 total |
| 18 | 5, 8, 18, 21 | 1 each | Slot 2 | 104 total |

Slot indices are zero-based. Thus the surviving completion space contains
12 + 276×26 = **7,188 complete labelled keys**. Counts retain all alphabet
and drift labels, including any equivalent readings. No language-score
completion or alias reduction is performed here.

Every nonempty period/drift row records matching-group sizes and membership
hashes, plus one full witness. Free primer entries are set to zero only for
that witness; the completion count still includes every possible value.
Witnesses are independently checked against all clues and by complete
ciphertext re-encryption. The displayed witness readings are not identified
as meaningful plaintext.

## Verification and reproducibility

Every drift-zero result agrees with Stage 54's ordinary-period census. The
length-five results agree exactly with the preserved Stage 67 artifact.
The artifact records all 468 period/drift rows, catalogue/reference/vocabulary
hashes, shared-input hash, native/controller source hashes, timings and the
hash of the prior census.

Three focused tests compare a persistent batch against the single-period
engine for all eighteen lengths on a planted eight-alphabet catalogue,
confirm that an expired deadline terminates the child, and reject unsorted
crib positions. All three tests pass. The underlying signature join also
retains Stage 67's full-catalogue planted controls and independent literal
small-Cartesian checks. An independent audit using adjacent-reference signatures and the Stage 64
structural certificates verifies all 468 rows and every surviving group
membership hash. It confirms the 12 length-17 and 276 length-18 parents.

```
python3 experiments/progressive_catalogue_batch.py --save-results data/progressive-catalogue-batch.json
python3 -m unittest discover -s experiments -p test_progressive_catalogue_batch.py
```

[Persistent native join](../experiments/progressive_catalogue_batch.cpp) ·
[Budgeted controller](../experiments/progressive_catalogue_batch.py) ·
[Batch tests](../experiments/test_progressive_catalogue_batch.py) ·
[Complete census](../data/progressive-catalogue-batch.json) ·
[Preserved Stage 67 outcome](progressive-catalogue.md)
