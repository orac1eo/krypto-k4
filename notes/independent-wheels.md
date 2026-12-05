# Allowing the two wheels to have independent alphabets

The shared alphabet in Stage 13 may be too restrictive. We now allow any
plaintext rank permutation P and any ciphertext rank permutation C,
independently, while retaining the same geared shift schedule.

```
C(ciphertext[i]) - P(plaintext[i]) = a*i + b*floor((i+offset)/q) + c  (mod 26).
```

Indices start at zero. Subtracting c from every ciphertext rank absorbs the
constant into its freely chosen alphabet, so we set c to zero without
losing a construction. Both a and b range over all 26 residues. For q from
1 through 97, every offset from zero through q−1 is tested. All 3,213,028
normalized labelled schedules fail.

This family permits all 26! choices for each alphabet. The two known
self-maps that constrained Stage 13 no longer require zero shift. Their
plaintext and ciphertext ranks can differ. The new solver does not impose
those self-map equations.

## Bipartite difference constraints

Represent a plaintext letter and the same ciphertext letter as different
vertices. Each observation joins a plaintext vertex to a ciphertext vertex
with rank difference a*i+b*floor((i+offset)/q). In a connected component,
fix a root rank to zero and propagate symbolic differences. Each vertex
then has rank A*a+B*b plus the arbitrary component translation. A cycle
requires its resulting coefficient expression to vanish modulo 26.

Exactly 87,408 schedules satisfy every cycle equation. For each of these,
at least two distinct plaintext vertices or at least two distinct
ciphertext vertices within one connected component receive the same rank.
Every such collision contradicts a bijective alphabet. Equal ranks across
the two different sides are permitted and are never rejected.

No schedule reaches the stage of arranging disconnected components into
the two alphabets. Had one survived, component translations would have to
be packed jointly into the two separate rank sets before it could define
a valid complete cipher. The current contradiction is independent of that
completion problem.

Periods greater than 97 produce at most one counter increment across the
97 positions. A period-97 schedule can place that increment at any observed
boundary. A constant initial counter value is absorbed into the alphabet
translation. Consequently the tested schedules also cover every larger
positive integer period for a single counter.

Run `python3 experiments/independent_wheels.py`.
[Symbolic graph solver](../experiments/independent_wheels.py)
