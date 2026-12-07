# Exact closure of the period-26 keyword-alphabet search

Stage 71 completes optimization of the entire Stage 54 period-26 family.
The verified maximum of the frozen fourgram objective is **−224005**.
The selected reading is:

```
AKSYYXFXFFQQBXADWEIRSEASTNORTHEASTLOOKQXRPJQAYERSHUSEUPRINGONHIBERLINCLOCKSZPRHZNKQVPQQIYCGBYTHOS
```

This is not a credible K4 plaintext. It is the same incumbent found during
the original Stage 61 execution; completing every remaining range did not
improve it. The result establishes an exact objective maximum within the
declared family. It does not establish unsatisfiability of that family or
prove that every lower-scoring reading is meaningless.

## Completed scope

The model remains

```
rank_C(C_i) = rank_P(P_i) + key[i mod 26] mod 26,
```

with zero-based positions, two independent alphabets from the fixed
77,744-entry catalogue, and unrestricted numerical key entries. The public
observations leave key slots 8, 9 and 10 free. There is no transposition or
additional key schedule in this experiment.

The complete compatible census contains **265,330,418 labelled alphabet
pairs**, representing **4,663,447,426,768 complete key labels**. The certified
simultaneous-reversal quotient retains **132,665,209 canonical parents**.
Every omitted label has an earlier retained mate with the identical reading
under key negation. Original pair ordinals and numerical assignment order
remain the tie rule.

The completed execution consists of two disjoint portions:

| Portion | Canonical parents | Durable chunks | Parents completed exactly |
| --- | ---: | ---: | ---: |
| Preserved Stage 61 prefixes | 22,500,000 | 225 | 39,896 |
| Stage 66 unary-bound tails | 110,165,209 | 1,107 | 637 |
| Complete union | 132,665,209 | 1,332 | 40,533 |

All six original ranges close exactly, with no uncovered interval or
overlap. The remaining parents were discarded only by the audited admissible
bounds. The exact evaluators examined 712,408,008 three-variable assignments
across the 40,533 completed parents. The much larger complete-key count is
the logical search scope, not a claim that every key was individually scored.

The new-tail run took **1,329.086744 seconds**, or 22.15 minutes, of elapsed
wall time. Native elapsed-time sums are 11,117.079545 seconds for the old
prefixes and 7,756.220483 seconds for the new tails. These sums combine
overlapping process intervals; they are neither total wall time nor measured
CPU time. The old controller was stopped after its durable prefixes were
preserved, so no complete old-run wall-time result is inferred here.

## Ordinary key lengths 1 through 26

Stage 54 found compatible catalogue parents only at lengths 24 and 26.
Stage 55 completed all 576 length-24 parents and their 6,843,672,576 labelled
keys, obtaining maximum score −237532. Together with this closure, those
results establish **−224005 as the exact fourgram maximum across ordinary
periodic key lengths 1–26 in the fixed catalogue**.

The combined ordinary-family scope is 4,670,291,099,344 labelled complete
keys. This subtotal adds only the length-24 and length-26 scopes. It retains
period and alphabet labels and does not deduplicate equivalent readings or
key schedules. Progressive-primer searches are separate and are not added
to this total. The same limitations about the language objective and the
catalogue apply to this combined result.

## Winning labelled construction

The preferred original pair ordinal is **89,100,361**. Its plaintext
alphabet ID is 9,438 and ciphertext alphabet ID is 59,373:

```
plaintext alphabet:  CABINETSDFGHJKLMOPQRUVWXYZ
ciphertext alphabet: ZXWVUQNMJIHGFEDBOTYRKPLACS
```

The catalogue recipes are `CABINETS / A-Z / forward` and
`SCALP / KRYPTOS / reversed`. These are catalogue identifiers without
independent historical significance. Assignment index 1,390 gives free
key values `(2, 1, 12)`. The complete key and reading are retained in the
archive manifest and independently verified by re-encryption and scoring.
The simultaneous-reversal mate has original ordinal 163,368,670.

An independent audit reconstructs the catalogue, reversal partition, native
input and raw checkpoint chains without using the Stage 66 validation
functions. It verifies all 26 distinct saved incumbents. The separate
Stage 55 exact optimizer confirms the winning parent's maximum score and
assignment, **−224005 / 1390**. Its native source hash and the audit's file
hashes are retained in the [audit record](../data/period26-closure-audit.json).

## Portable evidence

The [closure manifest](../data/period26-closure/manifest.json) binds sixteen
byte-preserved files:

- six original prefix checkpoints containing all 225 old chunks;
- six new tail checkpoints containing all 1,107 new chunks;
- the original plan, new plan, accepted snapshot manifest and terminal status.

The archive contains 17 JSON files including its own manifest and occupies
1,064,507 bytes. The 5,477,493-byte native input is deliberately omitted.
Verification regenerates it in memory from the pinned catalogue, clues,
fourgram counts and reversal mapping, then checks its original SHA-256:

```
10355c7a2d8060aa2b6c4cb1920c95d331b92546b0133779d41436474e484396
```

The original snapshot remains unchanged, including its native-input hash.
No checkpoint is relabelled as execution of a different engine. The archive
therefore retains both source manifests and the exact handoff split points.
It can be checked without the original machine-local run directories or a
C++ compiler, provided the pinned repository sources and data are available.

Extraction requires a terminal full-coverage status and all six tail writer
locks. It validates the evidence before copying, verifies the temporary
archive again, and publishes it by renaming the completed directory. A live,
incomplete or corrupted run cannot be archived as a completed search through
this interface.

The offline verifier checks recorded coverage, input provenance, counters,
incumbents and source identity. It does not replay all 132 million parent
evaluations. The exact-optimum conclusion also relies on the reviewed bound
proofs, tested native implementations and their preserved execution records.

## Verification

Seven tests cover compiler-free verification of the complete archive,
agreement with the independent audit, byte corruption, an incomplete tail
inside a newly checksummed envelope, altered preserved prefixes, incomplete
terminal status, missing status and rollback after a late busy writer lock.
All seven pass.

```
python3 experiments/period26_closure.py verify --directory data/period26-closure
python3 -m unittest discover -s experiments -p test_period26_closure.py
```

For a future terminal run, extraction requires a fresh destination:

```
python3 experiments/period26_closure.py extract \
  --run-directory /path/to/completed/stage66-run \
  --directory /path/to/fresh/closure-archive
```

[Extractor and offline verifier](../experiments/period26_closure.py) ·
[Tests](../experiments/test_period26_closure.py) ·
[Portable manifest](../data/period26-closure/manifest.json) ·
[Independent audit](../data/period26-closure-audit.json) ·
[Handoff protocol](period26-tail-handoff.md)
