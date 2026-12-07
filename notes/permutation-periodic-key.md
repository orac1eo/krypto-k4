# A two-observation obstruction to a permutation key

## Prespecified Stage 56 hypothesis

Restrict the period-26 model from Stage 54 so that its 26 numerical key
entries are a permutation of 0 through 25. This is an explicit additional
hypothesis: one complete alphabet cycle, with no repeated shift. It is not
an assertion about Sanborn's key, and a general periodic key need not have
distinct entries.

Before enumerating the 265,330,418 surviving catalogue alphabet pairs,
check whether repeated plaintext/ciphertext pairs force duplicate key
values. This structural preflight already decides the proposed family.
No native pair scan or timing extrapolation is needed.

## Exact certificate

The public observations include

| Plaintext position | Plaintext letter | Ciphertext letter | Zero-based phase modulo 26 |
| --- | --- | --- | ---: |
| 28 | R | P | 1 |
| 66 | R | P | 13 |

For any fixed plaintext rank alphabet A and ciphertext rank alphabet B,

```
key[1]  = rank_B(P) - rank_A(R) (mod 26),
key[13] = rank_B(P) - rank_A(R) (mod 26).
```

The values are equal, while the two phases are different. Thus no
permutation key can satisfy even these two observations. This excludes
the entire proposed restriction, including alphabets outside the keyword
catalogue. It is stronger than checking the finite catalogue pairs.
Changing the plaintext sign leaves the two required values equal. A common
starting phase or reversing phase direction cannot merge these two slots.

More generally, a periodic key with distinct entries can repeat the same
plaintext/ciphertext pair only at positions whose difference is divisible
by its period. For several repeated pairs, use the greatest common divisor of all
positive distances from the first occurrence of each pair. Every permitted
period must divide that gcd. Distances between other occurrences add no
new divisibility condition, since they are differences of these distances.
If there are no repeated pairs, this test imposes no period bound.

Here the gcd is 38, with positive divisors 1, 2, 19 and 38. Distinct
numerical values modulo 26 limit the key length to at most 26. The existing
phase-bijection test rejects period 1 using positions 22 and 31, and period
2 using positions 22 and 72. Thus period 19 alone survives these necessary
tests. This does not establish a compatible period-19 key or alphabets.
Stage 54 separately found no period-19 pairs inside its fixed catalogue;
that finite exclusion must not be extended to arbitrary alphabets.

The unrestricted period-24 and period-26 candidates from Stage 54 remain
open. The proof says that their keys must repeat a numerical value. It does
not exclude ordinary repeating keywords, multiple keyed layers, changing
rank alphabets, transpositions, or other ways to schedule shifts.

## Verification

The script retrieves the two observations from the repository inscription
and public clue positions. It searches for equal plaintext/ciphertext
pairs at different phases and stores the direct contradiction, reference
hash and requested hypothesis. It never chooses an alphabet or scores a
plaintext.

One control independently encrypts 97 letters with two different keyed
alphabets and a randomly permuted 26-entry key. Its full observation set
must have no such contradiction. Another enumerates every pair of
four-letter alphabets and every permutation key, checking a small negative
example directly and recovering a separately planted positive case. The
real-data test confirms the two positions, letters and phases from the
source fixture. A fourth test checks the gcd/divisor bound, the subsequent
phase-bijection exclusions and the absence of a bound when no pair repeats.

```
python3 experiments/permutation_periodic_key.py --save-results data/permutation-periodic-key.json
python3 -m unittest discover -s experiments -p test_permutation_periodic_key.py
```

[Certificate verifier](../experiments/permutation_periodic_key.py)
· [Recorded certificate](../data/permutation-periodic-key.json)
· [Tests](../experiments/test_permutation_periodic_key.py)
· [Unrestricted catalogue-key census](periodic-keyword-alphabets.md)
