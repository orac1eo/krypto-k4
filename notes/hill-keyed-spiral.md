# Hill blocks before a spiral and an unknown column order

## Prespecified Stage 53 scope

Apply an unknown invertible 3 by 3 matrix to the first 96 plaintext
letters in consecutive triples. The primary arm is linear; a separate
extension adds a constant three-entry vector to every block. Pass the
97th letter through with its numerical rank unchanged. This singleton
rule is an explicit length-preserving hypothesis, not a rule supplied by
the CTF source. No letter is inserted, removed or moved in the plaintext
clues.

Follow the block substitution by the fixed top-right clockwise width-12
ragged spiral and a downward eight-column transposition with every one of
the 8! column orders. Plaintext and ciphertext ranks independently use
A–Z or KRYPTOS. Separate signs are redundant because the matrix and bias
are unrestricted. The scope is 40,320 orders times four alphabet pairs
times two arms, or 322,560 labelled settings.

The verified PK10 construction contains a 3 by 3 Hill layer; PK9 supplies
the spiral and columnar composition. This experiment does not reproduce
the whole PK10 chain or claim that these operations are Sanborn's method.
The earlier Hill experiment tested aligned blocks without a transposition,
so its exclusions do not cover this composition.

For a proposed route R mapping output to source, undo R on the observed
ciphertext to obtain Q. Each clue at block coordinate r gives

```
P[3*b+r] = D[r,0]*Q[3*b] + D[r,1]*Q[3*b+1]
          + D[r,2]*Q[3*b+2] + bias[r]  (mod 26).
```

D is the inverse matrix. Each row has three unknowns in the linear arm,
or four including bias in the affine arm. The first fragment supplies
5, 4 and 4 equations to the three rows. Both fragments supply 9, 8 and 7.
At most nine or twelve independent parameters confront 24 observations.

Solve the first fragment, then all clues, over fields 2 and 13. The
artifact's `training_fits` field means first-fragment linear compatibility;
invertibility is not imposed at that preliminary stage. A failed system
supplies a linear contradiction certificate. For every jointly compatible
system, require an invertible matrix over both fields. If a row's affine
solution space is x0 plus the span of directions n_j, the actual solutions
x0 and x0+n_j span all its possible matrix rows. Multilinearity of the
determinant makes testing triples from these finite generator sets an
exact existence test for invertibility. At most 125 triples per field
are needed, rather than enumerating every key value. Combine successful
field witnesses with CRT and independently reproduce all 97 letters.

Freeze a pilot of the first 128 column orders, then run the complete scope
if the cost remains on the scale of minutes. Record first-fragment and
joint fits separately, rejection stage/prime/row counts, ranks and a
deterministic outcome digest. Any surviving witness remains a member of
an explicitly bounded family, not a verified K4 solution.

The solver's declared observation layout lies entirely inside complete
triples. It does not implement clue equations for the bypassed singleton.
The singleton rule is checked separately by complete encryption controls.

[Earlier Hill scope](hill-cribs.md)
· [Verified CTF constructions](ctf-late-solutions.md)
· [Route composition](keyed-spiral-periodic.md)

## Results

| Arm | Settings | First-fragment linear fits | Joint linear fits | Invertible joint fits |
| --- | ---: | ---: | ---: | ---: |
| Linear | 161,280 | 7 | 0 | 0 |
| Affine | 161,280 | 2,447 | 0 | 0 |

All 322,560 settings fail the full linear equations. These necessary
contradictions exclude the declared family before invertibility needs to
be tested on K4. Of the 2,454 settings reaching the second fragment, 2,452
fail modulo 2 and two affine settings fail modulo 13. First-fragment fits
in this table do not claim that an invertible first-fragment matrix exists.

The fixed 128-order pilot took 0.087 seconds and the complete scan took
25.64 seconds. These are local timings. The result retains counts by arm,
rejection stage, prime and inverse-matrix row, plus one contradiction
example per observed category. A category records the first contradiction
encountered by the declared test order; it is not a unique explanation of
why a setting fails. Tests visit the first fragment before the full clues,
then primes 2 and 13 and rows 0, 1 and 2.

The outcome digest is

```
471581e203c1c9f0bebfdb6e52cd283e581b59fba73cc0d662cb3859d44961b2
```

It covers every compact JSON `[column_order, results]` record with sorted
object keys and a trailing newline, in lexicographic column-order order.
Each result retains the full rejection certificate or verified witness.
The digest omits elapsed time. The artifact stores representative
certificates and aggregates rather than all rejected records.

## Controls and limits

Three focused tests pass. A literal forward encoder uses an independently
constructed spiral walk and row-filled column readout, an invertible
triangular matrix, both bias arms and every alphabet pair. It checks the
rank-preserving singleton and full recovery whenever the clue system
uniquely determines the key. Some planted systems retain a binary degree
of freedom; their particular witnesses still reproduce the ciphertext and
all clues. The tests do not silently declare those witnesses unique.

An exhaustive small-field test compares the finite-generator invertibility
decision with raw feasible-row enumeration. A third check reproduces the
published ALCHEMIST Hill operation and verifies representative K4 rejection
certificates by direct weighted sums. An independent audit additionally
checked 240 affine row-space systems over fields 2 and 3, 128 literal
composition plants and 256 sampled K4 settings and certificates.

The conclusion is restricted to three-letter blocks beginning at the
first plaintext letter, the stated singleton rule, the two fixed rank
alphabets, and this spiral/column composition. It does not cover other
block alignments, changing matrices, unknown alphabet permutations or
other treatments of incomplete blocks. No new plaintext follows from the
exclusion.

```
python3 experiments/hill_keyed_spiral.py --limit 128
python3 experiments/hill_keyed_spiral.py --save-results data/hill-keyed-spiral.json
python3 -m unittest discover -s experiments -p test_hill_keyed_spiral.py
```

[Experiment](../experiments/hill_keyed_spiral.py)
· [Results and certificates](../data/hill-keyed-spiral.json)
· [Controls](../experiments/test_hill_keyed_spiral.py)
