# Periodic substitutions on both sides of a route

## Prespecified construction

This test places a transposition between two independently keyed additive
substitutions. Earlier periodic-sum and spiral experiments put every key
in a single coordinate system. Here the first key advances in plaintext
order and the second in ciphertext order.

Let R map zero-based output position j to input position R[j]. The model is

```
C_rank[j] = s * P_rank[R[j]] + U[R[j] mod p] + V[j mod q]  (mod 26).
```

The intermediate symbols share a common numerical coordinate system.
There is no additional arbitrary intermediate alphabet permutation.
The outer plaintext and ciphertext rank alphabets independently use A–Z
or KRYPTOS, and s is either +1 or −1. Multiplying either free key by −1
or rotating its entries changes no allowed key space. Separate signs
and starting phases on U and V therefore need no additional enumeration.

Freeze p and q independently in {4,5,6,7}. Use the two K3 worksheet orders
42→14 and 14→42, closing empty cells after each turn, and the PK9-style
width-12 top-right downward clockwise spiral, skipping unfilled cells in
a row-filled 97-cell rectangle. The latter is an explicit ragged extension
of the published complete-rectangle route. These choices give 384 labelled
settings. They are a bounded hypothesis, not an exhaustive family of
layered classical ciphers.

For each setting, solve EASTNORTHEAST first and compute exact possible
letters in BERLINCLOCK. Test joint compatibility separately over the
fields modulo 2 and 13. Report the ranks of the full 97-position shift
map, the first fragment and all clues. Count any surviving complete
shift sequences by the image dimension, not by redundant component-key
assignments. Rejected settings retain an explicit linear contradiction.
An independent literal composition must recover planted keys' texts and
verify coordinate choices before the K4 results are interpreted.

## Results

Every setting contradicts EASTNORTHEAST alone. No setting reaches the
second-fragment prediction step, and no complete shift sequence survives.

| Route | Settings | First-fragment rejection modulo 2 | Rejection modulo 13 after passing 2 | Joint fits |
| --- | ---: | ---: | ---: | ---: |
| K3 widths 42→14 | 128 | 128 | 0 | 0 |
| K3 widths 14→42 | 128 | 116 | 12 | 0 |
| Ragged width-12 spiral | 128 | 114 | 14 | 0 |
| Total | 384 | 358 | 26 | 0 |

The complete shift-map ranks range from 7 through 13 and agree over both
prime fields. First-fragment ranks range from 5 through 12. Thus none of
these first-fragment systems has full rank 13, although compatibility still
requires testing its actual right-hand side. Every recorded rejection
includes weights whose linear combination of the first-fragment matrix
rows is zero, while the same combination of required shifts is nonzero.
These certificates verify each exclusion without searching key values.

This result closes the specified short-key, shared-coordinate construction
for the three routes. It leaves other periods, other routes, an arbitrary
intermediate alphabet or nonlinear substitution layers untested. It does
not establish that substitution layers separated by transposition are
generally reducible to the earlier periodic-sum family.

The planted control independently applies the first numerical shift,
literal worksheet turns or a direction-and-visited-cell spiral walk, and
then the second cyclic key. It covers all eight outer conventions, periods
(4,7) and (6,6), and shuffled clue order. Recovered complete shifts reproduce
the ciphertext; every forced plaintext letter matches the plant. A second
test verifies saved-style rejection certificates by direct linear sums.

Run `python3 experiments/interleaved_periodic_keys.py --save-results data/interleaved-periodic-keys.json`.
[Experiment](../experiments/interleaved_periodic_keys.py)
· [All matrices' ranks and contradiction witnesses](../data/interleaved-periodic-keys.json)
· [Independent composition tests](../experiments/test_interleaved_periodic_keys.py)
· [Source constructions](ctf-late-solutions.md)
· [Earlier one-sided spiral test](spiral-periodic-keys.md)
