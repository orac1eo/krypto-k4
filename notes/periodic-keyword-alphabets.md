# Independent keyword alphabets with a free periodic key

## Prespecified Stage 54 scope

Test

```
rank_C(ciphertext[i]) = rank_P(plaintext[i]) + key[i mod p] (mod 26).
```

Choose the plaintext and ciphertext alphabets independently from the
unchanged Stage 31 catalogue of 77,744 permutations. The catalogue uses
all frozen training words and its existing clue words, either unused-letter
tail, and complete reversals. Test periods 1 through 26 with every numerical
key entry free. No transposition, omission, row reset or irregular phase
schedule is added. The common-alphabet CTF constructions motivate examining
periodic shifts; two independent alphabets are a separate generalization,
not a verified feature of K4 or of those source recipes.

A starting key phase only rotates unrestricted entries. A constant shift
is absorbed into the key. Opposite plaintext signs are already covered:
reversing the plaintext alphabet changes its rank to 25 minus its old rank,
and the compensating constant is absorbed into the free key. This argument
uses the catalogue's closure under complete reversal. It would not by
itself justify an unspecified restriction to word keys.

There are 157,147,367,936 period/alphabet-pair labels before testing. The
number counts labels, including equivalent constructions and shorter-period
keys, not independent hypotheses or distinct plaintexts.

## Exact join and output policy

Within each key phase, subtract the first observation from every later
observation. The resulting vector of ciphertext-rank differences must equal
the vector of plaintext-rank differences. Build and hash these vectors
separately for the two alphabet roles. Matching signature groups represent
Cartesian products of alphabet choices without enumerating those products.
The equations are necessary and sufficient for a periodic numerical key;
alphabet bijectivity is guaranteed by catalogue construction.

First apply the existing phase-permutation contradiction test. It excludes
periods 1–7, 9, 10, 14, 15, 17, 21 and 25 irrespective of alphabet choice.
The remaining periods are 8, 11, 12, 13, 16, 18, 19, 20, 22, 23, 24 and 26.
They require respectively 16, 13, 12, 11, 8, 7, 9, 11, 9, 7, 5 and 1 rank
differences. Their unobserved key-slot counts are respectively
0, 0, 0, 0, 0, 1, 4, 7, 7, 6, 5 and 3.

Count every matching group exactly. Store its signature, group sizes,
Cartesian-product count, representative alphabet IDs and a digest of all
member IDs. Preserve the vocabulary and catalogue digests so membership
can be regenerated. For every nonempty period, retain one completed key
that re-encrypts the full ciphertext and its conditional forced mask.
An arbitrary completion is an existence witness, not a plaintext claim.

The completion arm is frozen to all fitting periods at most 18. First
compute its exact total completion count. If at most 1,000,000 labelled
completions remain, enumerate all of them, score with the existing frozen
fourgram objective excluding wholly known windows, and retain the global
top 100 with a digest of the full completion stream. Otherwise enumerate
none and report that the declared completion budget was exceeded. The
census is exact either way. Higher periods always remain factored, without
arbitrary language completion or a claim to have ranked their plaintexts.

## Results

The complete census took 5.16 seconds on the available machine. Periods
1 through 23 and period 25 have no matching alphabet pairs. Only periods
24 and 26 survive.

| Period | Matching signature groups | Alphabet-pair labels | Free key slots | Labelled complete keys |
| --- | ---: | ---: | ---: | ---: |
| 24 | 206 | 576 | 5 | 6,843,672,576 |
| 26 | 25 | 265,330,418 | 3 | 4,663,447,426,768 |

At period 24 the free zero-based slots are 10–14. At period 26 they are
8–10. All declared periods at most 18 are excluded, so the completion arm
has zero eligible readings. No language ranking was performed in this
stage. The sample witnesses assign zero to the free key slots solely to
verify existence and full re-encryption. They are not proposed plaintexts.

Allowing independent catalogue alphabets therefore changes the fixed
A–Z/KRYPTOS result: period 24 is now compatible. This does not establish
that its alphabets or key have any connection to Sanborn. Period 26 has
only one repeated-phase comparison, explaining why it admits a very large
fraction of catalogue pairs. Neither raw fit counts nor exact agreement
with the clues provide a significance calculation for these dependent
models.

The shorter-period exclusion applies to the frozen keyword procedure and
vocabulary, not all possible alphabet permutations. The large surviving
spaces remain explicitly open. Word keys, different unused-letter tails,
extra keying operations, transpositions and longer periods require separate
hypotheses and checks.

## Verification and reproduction

One test uses independently keyed alphabets, a reversed cipher alphabet,
a literal rotated-row encoder and both plaintext signs. The reverse-sign
case must recover the correctly shifted key under the reversed plaintext
alphabet. A second test compares joined alphabet pairs and all compatible
key completions with direct exhaustive numerical-key encryption on a small
catalogue, including an unobserved key phase. Both tests pass.

The artifact records all period counts and generic permutation-conflict
witnesses. Each surviving signature group records the SHA256 of compact
JSON `[plaintext_member_ids, ciphertext_member_ids]`, with IDs in catalogue
insertion order. This retains exact product counts and reproducible
membership without expanding hundreds of millions of alphabet pairs.
The catalogue digest hashes its complete alphabet strings, one per line.
The census digest hashes each complete period record as sorted-key compact
JSON followed by a newline, in period order. It is

```
887c8015eae1f6d196dd77b10d8b64050a81c6fefcc72782490cb90911518972
```

Reference, vocabulary and frozen scoring-count hashes are also retained.
The scoring table is not evaluated when the completion arm is empty.
Digests establish reproducibility, not independent mathematical correctness.

```
python3 experiments/periodic_keyword_alphabets.py --save-results data/periodic-keyword-alphabets.json
python3 -m unittest discover -s experiments -p test_periodic_keyword_alphabets.py
```

[Exact join](../experiments/periodic_keyword_alphabets.py)
· [Counts, groups and witnesses](../data/periodic-keyword-alphabets.json)
· [Tests](../experiments/test_periodic_keyword_alphabets.py)
· [Frozen alphabet catalogue](keyword-wheels.md)
· [Earlier fixed-alphabet and phase-permutation tests](periods.md)

A possible follow-up is exact optimization of the period-24 space under
a separately frozen language objective. Its five free slots are consecutive,
so a four-letter score produces factors involving at most four consecutive
key variables. Max-sum dynamic programming over the previous three values
could find an exact optimum without enumerating all 26^5 assignments per
alphabet pair. That calculation has not been performed here, and its optimum
would still be a language-model result rather than a correctness proof.
