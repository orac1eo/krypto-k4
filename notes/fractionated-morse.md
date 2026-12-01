# Fractionated Morse on the K4 plaintext

Neither public crib can occur in K4 under the American Cryptogram Association's Fractionated Morse system. Either crib alone eliminates every key. For `BERLINCLOCK`, the repeated letters of the ciphertext give a contradiction even if we discard both ends of each candidate encoding.

## Cipher and assumptions

A plaintext letter contributes its Morse marks. Adjacent letters have one `x` between them, or two at a word boundary. Each successive group of three symbols maps to a ciphertext letter. There are 26 possible triplets because `xxx` cannot occur. We allow any permutation of the 26 letters. This includes every keyword alphabet in the published construction. [American Cryptogram Association, Fractionated Morse](https://www.cryptogram.org/downloads/aca.info/ciphers/FractionatedMorse.pdf)

The ciphertext has 97 letters, giving a tape of 291 symbols. The crib `BERLINCLOCK` has ten internal gaps. Trying one or two separators independently gives 1,024 encodings of lengths 44 through 54. The search slides each encoding one symbol at a time across the tape. The same procedure gives 4,096 encodings for `EASTNORTHEAST`. The test uses no ciphertext position derived from a plaintext index. It needs no assumption about the total plaintext length.

For each placement, take the ciphertext letters whose entire triplets lie inside the crib. A key exists on these complete groups only if two triplets are equal exactly when their ciphertext letters are equal. The program indexes windows by this pattern of equalities. For the few survivors, each partially covered triplet at an endpoint also restricts the corresponding letter. A bipartite matching checks whether distinct letters can receive distinct triplets. Any matching on the letters present extends to a full alphabet.

## Results

An offset and a choice of word divisions count as one placement. Requiring a separator on each side is justified by the known interior positions of both cribs. The first two rows relax that requirement. Each row includes all three positions at which a crib can start within a triplet.

| Forward ciphertext | Flanking separators | Placements tried | Equalities fit on complete groups | Any key after checking endpoints |
| --- | --- | ---: | ---: | ---: |
| EASTNORTHEAST | Omitted | 1,011,712 | 20 | 8 |
| BERLINCLOCK | Omitted | 248,832 | 0 | 0 |
| EASTNORTHEAST | Required | 1,003,520 | 11 | 0 |
| BERLINCLOCK | Required | 246,784 | 0 | 0 |

Reversing the order of the 97 ciphertext letters gives zero matches on complete groups in all four rows. A global reversal of the three symbols inside each group is already absorbed by the arbitrary key.

A single ciphertext-letter substitution cannot rescue the ordinary forward model. The two interior cribs each need a correction in a group touching their own encoded span. The 29 intervening plaintext letters keep those two sets of groups disjoint. The lower bound concerns ciphertext errors with the public crib spellings held fixed. Extra symbols inserted inside a crib, a changing key, or a transposition of the ciphertext groups would change the model.

## A fixed stride after fractionation

The Stage 2 cyclic routes read ciphertext positions `(start + stride * i) mod 97`. Each of the 96 nonzero strides permits 97 starts, giving 9,312 routes. The inverse of each route also belongs to this family, so the scan covers both directions of transposition. [Stage 2 route definition](route-transfer.md#preserve-the-modular-permutation)

For each stride the search scans a circle of 97 letters and records the crib's first mark modulo 291. A different start rotates this circle by a whole triplet. Each local placement counts once per stride, trit offset and internal word division.

| Test on the circular tape | Count |
| --- | ---: |
| EASTNORTHEAST placements satisfying the triplet permutation | 4,788 across 85 strides |
| BERLINCLOCK placements satisfying the triplet permutation | 32 across 16 strides |
| Pairs of placements on the same stride | 2,773 across 16 strides |
| Pairs consistent with a single triplet permutation | 0 |

The last row already excludes all 9,312 routes without using either crib's index or an assumed plaintext length. As a separate count, restoring the linear start gives 38,983 ordered pairs with both flanks on the tape. Of these, 11,645 leave at least 42 symbols before the first mark and 59 symbols between the cribs. These minima allow for 21 leading letters and 29 intervening letters, each with at least one Morse mark and an adjacent separator. We impose no suffix length.

## Verification

```sh
python3 experiments/fractionated_morse.py --routes
python3 -m unittest discover -s experiments -p test_fractionated_morse.py
```

An independent regression check writes out the Morse spelling of `BERLINCLOCK` and visits all 248,832 offsets and word divisions. For each it counts distinct complete triplets, distinct ciphertext letters and distinct ordered pairs. Equality of all three counts is necessary and sufficient for a bijection on the complete groups. All placements fail this test.

The positive controls reproduce the ACA worked example and recover its fragments starting in all three triplet positions. A second control plants both K4 cribs at their published plaintext positions in a 97-letter message that encrypts to 97 letters. The search recovers their true trit offsets, word divisions and a compatible shared key. Applying an affine transposition with start 39 and stride 13 to the same ciphertext preserves a joint hit on the planted stride. A smaller test compares circular counting with direct scans of each linear start.
