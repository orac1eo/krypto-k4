# Complete scoring of the short progressive catalogue family

Stage 70 enumerates every key completion surviving the Stage 68 census:
12 labelled keys at primer length 17, and 276 alphabet/drift parents with
26 completions each at length 18. All **7,188 labelled keys** are retained;
none are removed as equivalent. They produce 3,594 distinct physical
readings. The independent Stage 68 census audit and completion audit both pass.

The fixed fourgram maximum is **−257398**, at primer length 18, drift 12,
plaintext alphabet ID 56,767 and ciphertext alphabet ID 38,036. The sole
free primer slot, zero-based position 2, has value 7. The reading is:

```
FCPXUQHPPIPGPRLTGZYZUEASTNORTHEASTSJZISXDKOGPFVVIJJMEQCCFNNBIKZBERLINCLOCKISRUAOIJYKZSMVCDVPEKCEJ
```

This is not a credible plaintext. The representative catalogue recipes are
`REPENTING / KRYPTOS / reversed` and `JIBS / KRYPTOS / forward`. They identify
catalogue entries, not historical evidence for those keywords.

## Exact scope and objective

The alphabet catalogue, primer schedule and drift labels are unchanged.
The implementation regenerates the surviving length-17 and length-18
signature groups and checks their membership hashes, free slots and saved
witnesses against Stage 68 before enumerating any completions.

For each labelled parent, clue positions force the observed primer entries.
The remaining entries are enumerated in ascending numerical order. Length
17 has no free entries; length 18 has one. Plaintext decoding uses the
index-based schedule, while a separate advancing phase/cycle loop re-encrypts
every completed reading. All 24 public observations are checked again.

Scoring uses the existing integer fourgram table and excludes windows wholly
covered by the public clues. There is no model tuning, extra word bonus,
manual candidate selection or ciphertext-dependent adjustment. Global ties
prefer primer length, drift, plaintext alphabet ID, ciphertext alphabet ID,
then assignment index. Every sorted result includes its full primer,
alphabets, physical reading and score.

The complete run took 6.314444 seconds, including membership regeneration,
enumeration, verification and scoring. This establishes the exact maximum
of the frozen scoring objective over the surviving catalogue family at
primer lengths 1–18, using the independently verified preceding census. It does not
prove that the family contains no meaningful text, exclude arbitrary
alphabets, or address longer progressive primers.

## Verification

Six planted known-alphabet cases cover lengths 17 and 18 with drifts 1, 13
and 25. They check that the true complete reading and primer occur exactly
once among the expected one or 26 completions. The controls test completion
mechanics, not whether the score selects a planted passage.

A separate saved-artifact test checks all 7,188 ciphertext reconstructions,
clues, direct fourgram-table scores, unique labelled identities, deterministic
sorting and complete per-parent assignment counts. It requires exactly
12 length-17 and 7,176 length-18 records across 288 parents.

The artifact binds the exact Stage 68 census, scoring counts, reference,
catalogue and implementation hashes. An independent audit reconstructs the complete parent set from a different
signature basis and verifies all 7,188 labelled completions, keys, readings,
scores and tie ordering. It also verifies all 3,594 simultaneous-reversal
pairs and confirms the maximum score of −257398.

```
python3 experiments/progressive_completions.py --save-results data/progressive-completions.json
python3 -m unittest discover -s experiments -p test_progressive_completions.py
```

[Literal enumeration](../experiments/progressive_completions.py) ·
[Planted and complete-artifact tests](../experiments/test_progressive_completions.py) ·
[All completed keys and readings](../data/progressive-completions.json) ·
[Exact preceding census](progressive-catalogue-batch.md)
