# Testing a parity rule outside the public K4 fragments

Use one-based positions and A = 0. Colin Patrick observed that the low bit of
the ciphertext index plus its position is constant for each repeated
plaintext letter in the public fragments. The odd class contains BEHIORS
and the even class ACKLNT. Both fragments contributed to the discovery.
Patrick gives exact null counts and describes the other statistics he tried.
[Original analysis and search history](https://www.kryptosbot.com/crib-parity)

An additional calculation conditions on the internal fit of each fragment.
Randomly permute the ciphertext letters within each fragment independently,
preserving its inventory. The 13-letter fragment has seven odd-indexed
ciphertext symbols and supports 80 internally consistent assignments of its
eight distinct plaintext letters to two classes. The 11-letter fragment has
eight odd-indexed symbols and supports 44 assignments of its nine plaintext
letters. Conditional on internal consistency, each assignment within a
fragment has the same probability, since it specifies one binary pattern
with the same inventory. Of the 3,520 pairs of assignments, 208 agree on
the four shared letters. The probability under these conditions is 13/220.
The calculation measures transfer between these particular fragments after
the rule has been selected.

Suppose a fixed binary function of plaintext accounts for the observed bit
at every position. Of the 73 unknowns, 42 have odd bits and 31 even. A single
odd position allows 20 plaintext labels over all assignments of the 13
unseen letters. An even position allows 19. Every one of the 42 × 31
cross-class pairs must contain different letters. The next two tests examine
whether this property can coexist with specific mechanisms.

## No aligned two-cube Trifid satisfies the global rule

The two independent cubes give six forward and seventeen inverse periods
when fitted to the cribs. None of those twenty-three settings can produce
a complete plaintext with the observed bit determined by its letter. This
covers periods 1–97, a first block beginning at position 1 and a short
last block. The test even permits the spare symbol and an unbalanced
partition of the twenty-seven plaintext cells. It excludes the conjunction
of those assumptions. [Trifid model and individual crib fits](fractionation.md)

There are short certificates in three forward cases.

| Period | Equality implied by the coordinate triples | Corrected bits |
| ---: | --- | --- |
| 7 | Plaintext positions 36 and 42 are equal | 1 and 0 |
| 16 | Plaintext position 45 equals the known T at 34 | 1 and 0 |
| 23 | Plaintext position 2 equals the known A at 23 | 1 and 0 |

For every viable period we also solved the full system. Each coordinate
class from the crib equations receives exactly one of the three digits.
Distinct observed letters within a cube must have different triples. Give
each of the 27 possible plaintext triples a free binary label. At each
position, one implication per possible triple enforces its observed bit
if the three reconstructed coordinates have those digits. A common
renaming of the digits allows the first coordinate class to take value
zero. The repository's solver branches on these digit variables and
propagates unit clauses using integer bitsets. A separate run in CaDiCaL
195 agreed on all 23 unsatisfiable formulas. In a separate encoding, requiring
each pair of opposite-bit positions to have distinct reconstructed triples
eliminates the cell-label variables. Glucose 4 also rejected all 23 settings.
Planted A–Z ciphertexts
with two independent cubes and a global plaintext parity rule pass in both
directions. Allowing any one of the 73 off-crib positions to violate the
binary rule still leaves zero fits. To check all positions efficiently,
relax six sites together. An unsatisfiable result rules out every one-site
relaxation in that group. Split any compatible group until it yields
single-site results. This relaxes a parity equation while leaving the
ciphertext and its cube coordinates intact. [Experiment](../experiments/parity_transfer.py) ·
[Tests](../experiments/test_parity_transfer.py)

## A two-row substitution which does satisfy the rule

Use two rows of 13 plaintext letters, with both row memberships and their
column order unrestricted. The observed bit selects the row. At position
*i*, add the periodic key value for that position to the plaintext column
modulo 13 to obtain the ciphertext column. We tested two ways of indexing
the visible column from the ordinary ciphertext index *c*. Adjacent pairs
use the integer quotient of *c* by 2. Residue pairs use *c* modulo 13.
Either index, together with the ciphertext parity, identifies one symbol.

For each known letter the plaintext column and the negative key shift
differ by the observed column. Connected letter and phase components
therefore have fixed relative columns. Enumerate component translations
that leave the letters in each row in distinct columns. Any such packing
extends to two complete rows, so this gives an exact decision procedure.

For both numberings, the only compatible key periods through 26 are
**16, 19, 23, 24 and 26**. Adding each possible letter to the public cribs
gives the following singleton domains at period 16.

| Column numbering | Forced plaintext outside the cribs |
| --- | --- |
| Residue | 3 B, 15 O, 17 R, 18 E, 36 I, 42 N, 43 R, 44 T, 45 E, 57 E, 93 E |
| Adjacent | 9 E, 15 O, 17 R, 18 E, 36 I, 42 N, 43 R, 44 T |

Seven predictions agree across the two column conventions. They depend
on the period and the shared shift rule. Neither convention fixes an
off-crib letter at period 26.

Both period-16 numberings require the consecutive letters NRT at positions
42–44. The letters-only transcriptions of all six Stage 5 books contain
zero occurrences among 3,291,160 overlapping trigrams, including word
boundaries. This counts against period 16 for ordinary English. The unusual
sequence was identified after looking at the model. Of the 1,343,117
overlapping 97-letter windows in the three held-out authors, 141,480
(10.53%) contain *some* trigram absent from the three training authors.
The historical K3 reading itself has two such trigrams, STX and TXC, across
the X separator. A novel trigram is therefore a reason to lower a hypothesis
in the queue and cannot by itself exclude it.
[Books and preprocessing](language-data.md)

To calibrate selection of the shortest period, shuffle ciphertext symbols
only among sites with the same ciphertext parity. This preserves every
position's observed bit, all 24 parity fits, and the complete ciphertext
histogram. With seed 7216, 142 of 199 shuffles admit a period of 16 or
shorter under at least one numbering. The ability to fit at period 16
occurs readily under this conditional null.

Run `python3 experiments/parity_transfer.py` from the repository root.
Add `--one-exception` to reproduce the one-site relaxation and
`--corpus /path/to/gutenberg.zip` for the optional English comparison.
