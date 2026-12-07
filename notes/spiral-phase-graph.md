# Periodic keys on both sides of spiral transposition

## Fixed scope

Extend the two-sided construction from Stage42 to all 2,341 distinct routes
in [the Stage40 catalogue](spiral-periodic-keys.md). The first and second
periods independently range over 4, 5, 6, and 7. Plaintext and ciphertext
use A–Z or KRYPTOS rank alphabets independently, with both signs of the
plaintext rank. This gives 37,456 route/period cases and 299,648 labelled
settings. Arbitrary key entries absorb starting key phases. No unknown
intermediate alphabet is introduced.

If route output position `j` reads plaintext source `i`, the constraint is

```
C_rank[j] + sign * P_rank[i] = U[i mod p] + V[j mod q] (mod 26).
```

This distinguishes the two coordinate systems explicitly: the first key
advances through plaintext positions and the second through ciphertext
positions. Spiral widths, corners, directions, reversed traversals and
inverses are exactly those previously frozen for Stage40.

## Exact graph calculation

Treat the two key phase sets as the vertices of a bipartite graph. Negating
the second set's potentials turns every observation into a directed
potential difference. A spanning forest assigns potentials; each extra
edge requires an integer cycle sum to vanish modulo 26. These checks are
necessary and sufficient, without division or a prime-modulus assumption.

The rank is the number of vertices minus the number of connected
components, including isolated vertices. Thus the ranks modulo 2 and 13
are equal. Each component contributes one free offset. A target difference
is fixed exactly when its two vertices lie in the same component;
otherwise its marginal domain is all 26 values. Several such unconstrained
target differences can nevertheless satisfy joint cycle constraints.

For a consistent crib fit, the number of distinct full-length shift streams
would be `26 ** (full_rank - crib_rank)`. Counting raw key slots would
incorrectly count component gauges. The runner implements this calculation
and re-encrypts its particular witnesses; the real scan produces none.

## Results

| Outcome | Settings |
| --- | ---: |
| Tested | 299,648 |
| Rejected by EASTNORTHEAST alone | 297,641 |
| Fit EASTNORTHEAST | 2,007 |
| Contradict an individually forced BERLINCLOCK letter | 2,005 |
| Rejected only by joint BERLINCLOCK constraints | 2 |
| Fit all 24 letters | 0 |

The last two rejections involve correlated component offsets: each second
fragment letter is individually possible, but the whole fragment cannot
be realized by one shared assignment. Absence of a marginal prediction is
not absence of a constraint.

This excludes the stated two-sided periodic construction for this route
catalogue and these periods and rank alphabets. It does not exclude other
periods, other spiral starting positions, unknown alphabet permutations,
or nonlinear substitutions. No language score or arbitrary plaintext
completion enters the exclusion.

The complete run took 19.90 seconds. Graph construction is shared across
the eight conventions; consistency uses sparse integer cycle relations.
The full, first-fragment and joint ranks each range from 4 to 13 over the
catalogue. The artifact contains the complete rank histogram and example
integer contradiction certificates for each observed convention/scope.

## Reproduction and checks

```
python3 experiments/spiral_phase_graph.py --save-results data/spiral-phase-graph.json
python3 -m unittest discover -s experiments -p test_spiral_phase_graph.py
```

Three focused tests compare all 384 earlier Stage42 settings with the
independent prime-field solver; encrypt plants using an independent spiral
walker and literal two-layer substitution under all eight conventions;
and check isolated vertices, forced differences, and integer cycle
certificates. All pass.

[data/spiral-phase-graph.json](../data/spiral-phase-graph.json) also contains
a SHA256 digest covering all 37,456 ordered route/period case records.
Each record contains the route label, periods, three ranks, and the eight
conventions' training/joint flags, forced holdout positions and conflicting
holdout positions. Records use compact JSON followed by a newline, in
catalogue insertion order and lexicographic period order. The digest is
`f38e31d11c6d17a96db328509d8cef1903f21cf12eb677f2c0cb330fac57a15e`.
The elapsed time is excluded from this digest.
