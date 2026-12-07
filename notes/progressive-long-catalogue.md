# Long progressive primers: exact catalogue census

Stage 72 completes the keyword-alphabet census for primer lengths 19–26
and all 26 drift values. Lengths **19–22 have no matching catalogue pairs**.
The first surviving length in this extension is 23, with 80 labelled
alphabet/drift parents. No key completion or language optimization is run.

The catalogue, plaintext/ciphertext independence, clues and model are
unchanged from Stage 68. Existing Stage 54 and Stage 68 sources and artifacts
remain unchanged. This stage neither removes equivalent labels nor assumes
closure of the catalogue under unit scaling.

## Exact counts

| Primer length | Forced phases | Free phases | Alphabet/drift labels | Complete labelled keys |
|---|---:|---|---:|---:|
| 19 | 15 | 0, 1, 17, 18 | 0 | 0 |
| 20 | 13 | 0, 14–19 | 0 | 0 |
| 21 | 13 | 13–20 | 0 | 0 |
| 22 | 15 | 12–18 | 0 | 0 |
| 23 | 17 | 11–16 | 80 | 24,713,262,080 |
| 24 | 19 | 10–14 | 15,224 | 180,882,068,224 |
| 25 | 21 | 9–12 | 10,575,012 | 4,832,526,683,712 |
| 26 | 23 | 8–10 | 6,043,764,144 | 106,225,198,594,944 |

Phase indices are zero-based. The last column is computed exactly as the
sum of matching alphabet-pair counts times 26 to the number of free phases;
it does not count evaluated plaintexts. Every one of the 208 period/drift
rows retains its exact group sizes and membership hashes. Every nonempty
row also retains a fully re-encrypted clue-compatible witness with free
primer entries set to zero. These witnesses are feasibility examples.

At length 23, the nonzero drift counts are 2 pairs each for drifts 1, 12,
14 and 25, and 18 pairs each for drifts 5, 8, 18 and 21. Its 80 parents and
six consecutive free variables offer a bounded future optimization problem
for the existing fourgram factor method. That optimization is not part of
this census. The much larger length-25 and length-26 families have not been
expanded.

## Drift parity is a clue-membership identity

Every same-phase clue comparison in all eight lengths spans exactly two
primer cycles. The matching equation therefore has the form

```
Delta rank_C - Delta rank_P = 2*d mod 26.
```

Adding 13 to d leaves every signature equation unchanged. The implementation
computes all 26 drift rows and verifies exact equality of the matching group
lists for every pair d and d+13. This identity is not used as a plaintext
quotient.

For length 26, the sole repeated-phase observation compares positions 22
and 74, whose plaintext letters are E and K. Their separation is 52 = 2×26.
For any observed phase with reference cycle q, replacing d by d+13 and its
primer entry K by K−13q preserves every clue in that phase. At an unobserved
position with cycle parity opposite to q, however, the resulting plaintext
rank changes by 13. The physical letter generally changes. A dedicated
control verifies equal clue compatibility but different complete readings.

Consequently, completion of the ordinary period-26 family at drift zero
does not also complete the progressive drift-13 family, despite their
identical catalogue memberships.

## Compact execution and timing gate

One native process reads the observed ranks once. For each primer length it
builds plaintext and ciphertext signature dictionaries, emits each dictionary's
member lists once, and represents drift matches by pairs of dictionary IDs.
The controller constructs the same canonical JSON membership hashes used
by Stage 54. This avoids repeatedly transmitting tens of thousands of
member IDs for every length-26 drift. It never materializes an alphabet-pair
Cartesian product.

The frozen pilot evaluates lengths 19 and 26, covering the long signature
and large-membership cases. After shared setup, it forecasts completion using
the larger measured per-period elapsed time for each of the six remaining
lengths. Continue only if total projected elapsed time is at most 120 seconds.
The controller also enforces the remaining receive-time deadline, retaining
only fully received period results if interrupted. Initial preparation and
input writes are not independently interruptible.

Shared setup took 11.709057 seconds. Lengths 19 and 26 took 3.995934 and
0.625966 seconds respectively, including result summarization. The pilot
finished at 16.330977 seconds and forecast 40.306582 seconds for the full
scope. All eight lengths completed in 39.550664 seconds. Input size was
9,728,666 bytes, sent once. These timings describe this run under concurrent
host load, not a stable throughput guarantee.

## Verification

All eight drift-zero counts and every matching-group membership hash agree
exactly with Stage 54. This includes 576 pairs in 206 groups at length 24,
265,330,418 pairs in 25 groups at length 26, and zero pairs at the other six
lengths. All 104 drift-parity comparisons match exactly.

Three focused tests pass. They compare every drift at all eight lengths
against literal Cartesian recovery on planted eight-alphabet dictionaries,
verify that planted unknown alphabet pairs survive the join, demonstrate
the physical-reading distinction between d and d+13, and reject invalid
scope or unsorted inputs. An independent Python census rebuilds both
signature dictionaries and verifies all 208 rows, their membership hashes,
the 104 drift-parity identities, drift-zero agreement and every saved witness.

```
python3 experiments/progressive_long_catalogue.py --save-results data/progressive-long-catalogue.json
python3 -m unittest discover -s experiments -p test_progressive_long_catalogue.py
```

[Compact native join](../experiments/progressive_long_catalogue.cpp) ·
[Controller and cross-checks](../experiments/progressive_long_catalogue.py) ·
[Literal tests](../experiments/test_progressive_long_catalogue.py) ·
[All exact counts and witnesses](../data/progressive-long-catalogue.json)
