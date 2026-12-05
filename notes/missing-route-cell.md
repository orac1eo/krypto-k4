# A deleted cell on a modular worksheet

K2 supplies an example of an omitted ciphertext letter. K3's two complete
worksheet turns send one-based input position *i* to 192*i* modulo 337.
Suppose K4 started with 98 letters, with one ciphertext letter dropped after
transposition and its corresponding plaintext letter absent from the retained
reading. On the full worksheet, send position *i* to *m i* modulo 99.
All 60 invertible multipliers are included. This is a transfer of K3's
modular form. A specific 98-cell rectangle need not realize each multiplier.
[K2 correction](material-clue.md) · [K3 derivation](route-transfer.md#preserve-the-modular-permutation)

Try all 98 places for the missing input. Its destination uniquely determines
the missing output. Count plaintext clue positions in the 97 retained letters.
A periodic shift advances on the 98-cell input or output clock, including
the missing cell. Each rank alphabet is independently ordinary or KRYPTOS,
and the key is free at each phase under the C−P or C+P rule. All ranks and
shifts use arithmetic modulo 26.

| Period | Fitting labelled settings | Most repeated-phase comparisons |
| --- | ---: | ---: |
| 1–21 | 0 | — |
| 22 | 2 | 2 |
| 23 | 0 | — |
| 24 | 635 | 1 |
| 25 | 35 | 2 |
| 26 | 2,652 | 2 |

Both minimum-period settings use *m* = 74 and shift on the output clock.
The 24 clues determine all 22 shift values under each setting. Both pass
two independent phase equalities. One equality in both settings links
retained plaintext positions 34 and 67. The 97 retained letters therefore
have a unique reading conditional on each setting. The dropped letter itself
remains free. Input and output positions below count from one on the full
worksheet. The first key value applies to output position one.

**Missing input 23, output 19.** Both alphabets are KRYPTOS, with K = C − P.

```text
key      2 16 10 2 14 5 15 4 10 20 15 16 21 7 7 13 1 19 0 12 16 21
reading  ZERAWWDWQJYOTUMEYTVSQEASTNORTHEASTXPRXNVPZOFDGWKWRPHXSDDEQJKJPIBERLINCLOCKMYWAOSHZQSIJXKSMPMQPJML
```

**Missing input 33, output 66.** Both alphabets are ordinary, with K = C + P.

```text
key      8 14 20 17 12 24 25 5 8 23 22 17 16 1 8 4 12 19 1 23 5 22
reading  QQXGUSXIZVRDAEJPYEWUBEASTNORTHEASTHHBUOKWJMALPZOMGPZICYWCQRMZCDBERLINCLOCKCCSSGMIAOYJKQWWNBGBUYYZ
```

Reinserting an arbitrary letter at the missing plaintext position, encrypting
all 98 cells, and removing the indicated output reproduces K4 in both cases.
The two readings agree at only three of the 73 off-crib positions, giving
17 Y, 51 P and 58 Q. Both use the same ciphertext and clues.

Scoring the 75 trigrams touching an off-crib position gives −357.734 and
−359.222, respectively. Across the twelve Stage 5 control passages with the
same cribs inserted, scores range from −195.175 to −166.104. Higher scores
mean higher probability under the corpus model. The large gap argues
against these two shortest-period readings as English K4 candidates.
[Language model](language-data.md)

Run `python3 experiments/missing_route_cell.py` for the counts, keys,
re-encryption checks and scores. A second enumeration using the inverse
multiplier 95 and ordered lists of retained inputs and outputs reproduced
both period-22 settings. A small planted case checks deletion at differing
input and output positions. [Implementation](../experiments/missing_route_cell.py)
· [Tests](../experiments/test_missing_route_cell.py)
