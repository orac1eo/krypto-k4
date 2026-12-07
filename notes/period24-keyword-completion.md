# Exact period-24 keyword-alphabet completion

## Prespecified Stage 55 scope

Regenerate every matching period-24 group from Stage 54 and verify its
catalogue and membership digests before expanding all 576 alphabet pairs.
Retain every pair label, including any equivalent constructions. The five
free key slots are 10 through 14, numbered from zero. Their 26^5 assignments
give 6,843,672,576 labelled completions across the complete family.

Maximize the unchanged integer fourgram score, excluding windows wholly
inside the public clue positions. Do not alter training counts, smoothing,
alphabets or the completion family after observing results. Save the exact
best key and reading for every pair. Within a pair, ties choose the smallest
base-26 assignment index in increasing free-slot order. Global presentation
sorts by decreasing score, then plaintext alphabet ID, ciphertext alphabet
ID and assignment index.

Every four-letter window depends on at most four consecutive free slots.
Accumulate exact score factors for those intervals. Dynamic programming
retains the last three values and the best prefix, eliminating one earlier
variable when a fourth is introduced. It evaluates 26 + 26^2 + 26^3 +
2 times 26^4 transitions per pair, or 536,964,480 across all pairs. This is
exact optimization of the full implicit space, not enumeration of all its
keys. Factor-table construction is additional work and is counted separately.

Use Python to prepare and independently verify results, with C++17 for
factor construction and dynamic programming. Run a fixed first-four-pair
pilot before the complete family. Every returned reading must reproduce
all 97 ciphertext letters, all 24 public letters and its score under the
existing Python scorer.

Controls use all twelve previously frozen held-out passages with seeds
55013 through 55024, independently drawn catalogue alphabets and period-24
keys. Supply the true alphabets and observed nineteen key entries, leaving
twenty plaintext letters controlled by the five unknown entries. These
are conditional completion checks on previously used texts, not new blind
recovery experiments. Keep all outcomes and do not tune after failures.
Independent small-domain factor enumeration checks the five-variable
elimination and ties; a separate actual-text control compares every key
completion directly in Python when two key slots remain free.

An exact optimum under this objective does not prove that no meaningful
message occurs elsewhere in the family, nor that a high-scoring reading
is K4. The period-26 census remains outside this computation.

## Exact factorization and work counts

A factor ending at variable j depends on a suffix of at most four values.
Before a transition, the stored state contains the previous three values
and the best full prefix attaining its score. Adding the next variable
makes every factor ending there evaluable. Earlier values can then be
eliminated because no later factor refers to them. Equal-score prefixes
retain their smaller numerical assignment index, preserving the declared
lexicographic tie rule through elimination.

The complete run performed:

| Quantity | Count |
| --- | ---: |
| Alphabet-pair labels optimized | 576 |
| Implicit complete-key labels | 6,843,672,576 |
| DP transitions evaluated | 536,964,480 |
| Fourgram evaluations during factor construction | 2,189,995,776 |
| Entries in accumulated factor tables, summed across pairs | 547,493,184 |
| Entries in ending-factor tables, summed across pairs | 536,964,480 |
| DP state entries created, including initial states | 30,776,256 |
| Maximum retained states in one DP layer | 17,576 |

These counts describe different work and storage units. In particular,
DP transitions alone do not measure total execution work, and factor-table
entries are not simultaneously resident for all pairs. Each job is completed
before the engine reads the next one. No claim is made that all implicit
keys were individually scored.

The first-four-pair pilot took 0.356 seconds in the native engine and
1.814 seconds including catalogue regeneration and independent verification.
The complete run took 45.845 native seconds and 47.945 seconds including
preparation and verification, excluding the subsequent controls. The twelve
controls required another 0.973 native seconds. These are local measurements,
not hardware-independent bounds or a comparison with an implemented brute
force baseline.

## Results

The highest score is −237,532 under the unchanged integer objective. Its
reading is

```
XAGFHOURMCOOKINGWIOSIEASTNORTHEASTAYTZKIVVXRZALBYPACDNXBCIZPFUMBERLINCLOCKXPKLQQDXTBNQWSXUHHZANPE
```

This does not form a coherent English message. The earliest winning label
uses plaintext alphabet ID 13,554 and ciphertext alphabet ID 8,383. Their
catalogue representatives are COMPILED with a KRYPTOS tail and BRESSED with
a reversed KRYPTOS tail respectively. The artifact gives the complete
alphabets and numerical key; these representative word labels are not
historical claims about Sanborn's keys.

The best score occurs under two alphabet-pair labels. All 576 pair winners
were retained, producing 288 distinct texts. Reversing both alphabets and
negating the numerical key preserves the physical ciphertext and plaintext,
so the family contains equivalent labelled constructions. No such pair was
removed before optimization or from the result record.

All twelve conditional controls recover their full reference texts,
including all 73 hidden positions. Their true alphabets and nineteen
observed key slots were supplied, fixing 77 letters before optimization;
only twenty letters depend on the unknown slots. The passages had already
been used in earlier research. This confirms conditional completion on the
frozen cases, not alphabet discovery or unseen-text recovery. No objective
parameter was changed.

Each of the 576 reported keys and the twelve control keys was independently
re-encrypted, checked against the supplied plaintext observations and
rescored in Python. Agreement proves membership in the tested family and
correct evaluation of its objective. It does not make a maximum-score text
a solution or prove that meaningful text is absent elsewhere in the family.

## Reproduction and verification

The native DP was compared with direct complete enumeration on sixty random
five-variable factor systems over domains of sizes 2, 3 and 4, including
complete ties. A separate independently encrypted text checks every one of
676 two-slot completions against the Python scorer, including the exact
tie-selected reading. Another check compares a four-variable letter factor against the complete
fourgram score table, including the alphabet-dependent assignment tie.
A preparation check rejects unsupported nonconsecutive free slots. All four
tests pass; compiler-dependent tests are skipped when g++ is unavailable.

The result records all alphabet-pair IDs and full alphabets, every optimum,
key, reading and work count, plus source-census, scoring-count and native
source hashes. Regeneration checks every Stage 54 group and its membership
hash before expanding the 576 pairs.

```
python3 experiments/period24_keyword_completion.py --limit 4
python3 experiments/period24_keyword_completion.py --controls --save-results data/period24-keyword-completion.json
python3 -m unittest discover -s experiments -p test_period24_keyword_completion.py
```

[Python preparation and verification](../experiments/period24_keyword_completion.py)
· [Native factor and DP engine](../experiments/period24_complete.cpp)
· [All pair optima and controls](../data/period24-keyword-completion.json)
· [Independent tests](../experiments/test_period24_keyword_completion.py)
· [Source census](periodic-keyword-alphabets.md)

An independent audit reconstructed all 576 outputs, pair memberships, keys,
scores and ciphertexts. All 288 simultaneous-reversal mates have equal
optimum scores and observed winner texts, with negated numerical keys.
The audit also checked 66 additional small-domain factor systems and directly
enumerated all 456,976 assignments in a four-variable letter-factor example.
These comparisons agree without repeating the complete native run.
