# Ragged spiral routes with periodic keys

## Prespecified scope

This experiment transfers the spiral layer of the public PK9 construction,
without assuming that PK9 supplies K4's algorithm. Existing column-run and
K3 worksheet routes do not enumerate these spiral permutations.

For each width 2 through 96, place the 97 positions row by row in a bounding
rectangle. Traverse nested rectangular shells from each of four corners in
either direction, skipping nonexistent cells of the final row. Include the
reverse traversal (outward spiral), and the inverse of each resulting
permutation (spiral fill versus spiral read). Deduplicate exact permutations.
These are geometric corner starts; arbitrary cyclic starting positions and
other conventions for navigating the ragged edge are outside this scope.

For every route, test substitution before and after transposition, ordinary
and KRYPTOS plaintext/ciphertext rank alphabets independently, and both
K=C-P and K=C+P. Keys are either one arbitrary periodic array of period 1
through 26 or a sum of four arbitrary arrays of periods 4,5,6,7. Free array
entries absorb arbitrary key phases.

Fit EASTNORTHEAST first, then predict the possible BERLINCLOCK letters.
Report exact joint compatibility, marginal prediction strength, and the
rank of the full clue restriction. A full-rank restriction that accepts any
24 clue values is saturation, not evidence for a mechanism. The layered
model is solved separately modulo 2 and 13; all statements concern finite
specified families. Positive controls must independently construct spiral
walks and encrypt both layer orders before interpreting the real result.

## Results

The catalogue contains 2,341 distinct permutations. Counting both layer
orders and eight alphabet/sign conventions gives 973,856 single-period
settings and 37,456 four-period settings.

The PK8 sum of periods 4,5,6,7 has **no joint fit**. Of 37,036 settings
fitting the first fragment, 29,479 contradict an individual marginal
prediction; the remaining 7,557 fail when the second fragment is imposed
jointly. This excludes the specified one-sided four-key construction around
all routes in this catalogue. It does not cover keys on both sides of a
transposition, unknown alphabets, or arbitrary cyclic spiral starts.

Single-period keys retain 2,407 joint fits:

| Period | Joint fits |
| --- | ---: |
| 1–21 | 0 |
| 22 | 3 |
| 23 | 41 |
| 24 | 243 |
| 25 | 436 |
| 26 | 1,684 |

Of these, 1,080 have rank 24 on the 24 clue equations and would accept
arbitrary clue values. Among all survivors, 1,101 predict no individual
second-fragment letter from the first fragment, 1,303 predict one, and just
three predict two. These are labelled mechanism settings, not independent
statistical trials. The period-22 cases fix every key slot; the remaining
survivors have between zero and four unconstrained key slots. No English
plaintext claim follows from these algebraic fits.

Three tests compare shell enumeration with an independent turning walker
at every width and corner/direction, match the original complete PK9
rectangle, and plant independently encrypted single and layered keys under
both orders and all eight conventions. The turning walker caught an
inner-line direction error during development; the corrected generators
agree on every tested route.

Run `python3 experiments/spiral_periodic_keys.py` to regenerate
[data/spiral-periodic-keys.json](../data/spiral-periodic-keys.json), including
every survivor and its exact crib ranks, remaining key dimensions, and
number of marginally predicted letters. The complete scan took approximately
five minutes on the available CPU. Run the focused tests with
`python3 -m unittest discover -s experiments -p test_spiral_periodic_keys.py`.
