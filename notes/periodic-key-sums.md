# Independent periodic keys and a prediction at position 69

PK8's published construction applies four substitutions in the same
KRYPTOS alphabet, using METE, METER, METIER and MASTERY. The repository's
late-CTF check reproduces all 153 ciphertext letters. Sequential additions
in one rank alphabet combine into a sum of periodic numerical keys with
periods 4, 5, 6 and 7. The following test permits every numerical key value,
so its exclusions also cover those particular words.
[Published construction](https://github.com/TTFH/KRYPTOS/blob/496976ebe008f9a5eaef8c52bb8ad06c3a4917f5/src/ctf/PK8.h)
· [Offline verification](../experiments/ctf_late_solutions.py)

At one-based position i, define K[i] as the sum of independent key entries
indexed by (i−1) modulo their respective periods. Plaintext and ciphertext
ranks independently use ordinary or KRYPTOS alphabets, with either K=C−P
or K=C+P. Each periodic key is unrestricted. Different starting phases are
already represented by rotating its freely chosen values.

## The four PK8 periods contradict the second fragment

For every sum of periods 4, 5, 6 and 7, the following identity holds over
the integers, before reduction modulo 26.

```
K[69] = K[29] + K[30] + K[31] + K[32] + K[33] + K[34]
      - K[22] - K[23] - K[24] - K[25] - K[26].
```

All terms on the right are fixed by EASTNORTHEAST. All eight conventions
fit that first fragment, but the identity predicts the following plaintext
letter at position 69. The second public fragment requires N there.

| Plaintext ranks | Ciphertext ranks | K=C−P | K=C+P |
| --- | --- | --- | --- |
| Ordinary | Ordinary | U | G |
| Ordinary | KRYPTOS | S | I |
| KRYPTOS | Ordinary | S | M |
| KRYPTOS | KRYPTOS | T | Q |

Thus the entire unrestricted four-key family at these periods is excluded
under all eight conventions. The other ten letters of BERLINCLOCK each
remain individually unrestricted after fitting the first fragment; their
joint values can still be correlated. The model has 22 named key entries
but only 18 independent dimensions of the complete 97-position keystream
over each of the fields modulo 2 and 13.

## Broader prespecified period sets

The extension includes all 300 pairs of distinct periods from 2 through
26 and all 220 triples from 2 through 13. Together with the four-period
primary model, this gives 521 period sets and 4,168 labelled conventions.
Linear systems are solved separately modulo 2 and 13. Existing exclusions
of autonomous recurrences through order nine do not cover these larger
periodic-sum spaces.

| Family | Period sets | Sets with a joint fit | Conventions fitting first fragment | Conventions fitting both |
| --- | ---: | ---: | ---: | ---: |
| Primary 4,5,6,7 | 1 | 0 | 8 | 0 |
| Pairs 2–26 | 300 | 122 | 2,139 | 949 |
| Triples 2–13 | 220 | 36 | 1,447 | 267 |

Among the trained pair models, 555 convention settings contradict at least
one individual second-fragment letter; another 635 fail only when the
second-fragment letters are imposed jointly. The corresponding triple
counts are 415 and 765. An individually unrestricted letter does not imply
that arbitrary combinations of all eleven letters are attainable.

The smallest fitting model spaces have dimension 24 over each field,
containing 26^24 possible complete keystreams before using the clues.
This criterion counts distinct 97-position keystreams and removes all
redundancy between component keys. It uses the exact cardinality
2^rank_mod2 times 13^rank_mod13, rather than the raw sum of key lengths.
Eight period sets attain this minimum.

| Periods | Fitting conventions | Remaining keystream dimensions mod 2, mod 13 | Complete readings per convention |
| --- | ---: | --- | ---: |
| 7,18 | 1 | 1,1 | 26 |
| 9,16 | 8 | 0,0 | 1 |
| 12,15 | 1 | 1,1 | 26 |
| 5,8,13 | 8 | 0,0 | 1 |
| 6,7,13 | 2 | 1,1 | 26 |
| 7,8,11 | 8 | 0,0 | 1 |
| 7,9,10 | 4 | 1,0 | 2 |
| 7,9,12 | 1 | 1,1 | 26 |

For 9,16; 5,8,13; and 7,8,11, the 24 clue equations have full rank in the
24-dimensional keystream space. They would fit any assigned values at those
positions. Their conditional full readings therefore provide no selective
evidence from crib agreement. The script prints all minimum-model masks
and verifies complete readings by recovering component keys and reproducing
the full ciphertext. A question mark denotes an individually unforced
letter; the unforced positions need not vary independently.

A bounded next check can constrain the 24 fully determined readings to
human-chosen component keys. For these three period sets the periods are
pairwise coprime, so a fixed keystream leaves only constant transfers
between the component keys. Enumerate their 26 or 676 decompositions and
test whether each component is a cyclic rotation of a word of the required
length in the fixed training vocabulary, allowing either rank alphabet.
This would test key structure without selecting an unrestricted English
plaintext by its score. The vocabulary and allowed rotations should be
fixed before evaluating the results.

Run `python3 experiments/periodic_key_sums.py`. The output includes the
rank and remaining-dimension distributions, exact possible letters in the
second fragment, minimum-model masks and complete-key witnesses. An
independent cyclic-key encoder supplies a positive control whose complete
97-letter reading is recovered from the 24 positions. Another test compares
conditional predictions with exhaustive binary keys. The position-69
identity is also tested directly as an integer vector equation.
[Experiment](../experiments/periodic_key_sums.py)
· [Tests](../experiments/test_periodic_key_sums.py)
· [Earlier recurrence scope](running-keys.md)
