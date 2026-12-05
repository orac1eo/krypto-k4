# Hill blocks and the information carried by parity

A Hill cipher multiplies blocks of letter ranks by a fixed invertible matrix
modulo 26. We also allowed a constant vector added to every block. The inverse
has the same affine form, so each revealed plaintext letter gives one linear
equation in a row of the inverse matrix and its optional bias. Ciphertext
blocks are fully available even where the plaintext block is only partly
known. This uses every crib letter without guessing its unknown neighbours.

We tried block sizes 2–4, every block alignment, independent ordinary and
KRYPTOS rank alphabets, and both linear and affine maps. All 72 labelled
settings fail already modulo 2. This excludes even singular inverse maps
within those settings. Reducing the equations modulo 2 is an exact necessary
condition for a solution modulo 26. The calculation imposes no global parity
hypothesis on the unknown plaintext.

| Block size | Settings | Inconsistent modulo 2 |
| --- | ---: | ---: |
| 2 | 16 | 16 |
| 3 | 24 | 24 |
| 4 | 32 | 32 |

EASTNORTHEAST alone excludes every setting at sizes 2 and 3. At size 4 it
leaves 28 of 32 settings consistent over both prime fields. Adding BERLINCLOCK
eliminates all 28. A plaintext block may start before the inscription or end
after it under an offset alignment. Such incomplete ciphertext blocks are
ignored. Both public fragments lie within complete blocks for these sizes.

## Where increasing the block size removes constraints

The same equations give the following boundary at sizes 5–8. A free parameter
is a coefficient that can vary independently after row reduction over the
specified field. Each listed pair gives the dimension modulo 2 and modulo 13.
These counts include matrix entries and optional biases.

| Block size | Consistent settings / tested | Free parameter pairs among survivors |
| --- | ---: | --- |
| 5 | 8 / 40 | (7,6), (8,6), (9,6) |
| 6 | 32 / 48 | (12,12), (13,12), (18,18), (19,18) |
| 7 | 50 / 56 | (25,25), (27,25), (28,25), (32,32) |
| 8 | 58 / 64 | (40,40), (48,48) |

All eight size-5 survivors require an affine bias. Thus an ordinary linear
Hill map is excluded through size 5. The consistent larger settings still
need an invertible matrix over both fields. Consistency alone supplies no
complete reading or prediction for the remaining letters. For example, the
smallest affine solution space at size 5 contains 2^7 times 13^6 assignments
before requiring invertibility. Further work needs a source for the matrix
or a recovery benchmark that can distinguish such large spaces.

The scope includes a fixed aligned block map with fixed alphabets. It does
not establish a bound for a preceding transposition, a changing matrix,
or freely permuted alphabets.

Run `python3 experiments/hill_cribs.py`. The planted control uses independently
generated ciphertext blocks and upper-triangular inverse matrices with unit
diagonal, ensuring invertibility over both fields. It recovers the exact
matrix and bias at every tested offset and alphabet pair. The regression
suite also checks the 72 K4 contradictions and a deliberately inconsistent
system. [Solver](../experiments/hill_cribs.py) · [Tests](../experiments/test_hill_cribs.py)
