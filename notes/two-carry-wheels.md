# Two independent carry counters

A single carry counter failed even when the two alphabets were independent.
We added a second counter, retaining independent arbitrary plaintext and
ciphertext rank permutations and one common advance per character.

```
C(ciphertext[i]) - P(plaintext[i]) = a*i + b*floor(i/q) + d*floor(i/r)  (mod 26).
```

The initial shift is absorbed into the ciphertext alphabet. Positions count
from zero and both counters start at zero. We tested every 1 ≤ q ≤ r ≤ 97
and every coefficient a, b, d modulo 26. Periods above 97 have no increment
within the inscription and are represented by period 97. Independent
nonzero counter phases remain outside this experiment.

## Exact enumeration and alphabet completion

For each of the 4,753 period pairs, the bipartite observation graph expresses
vertex ranks as three-coefficient linear forms. Its cycles give homogeneous
linear constraints on a, b and d. We enumerate the nullspaces modulo 2 and
13 and combine their vectors using the Chinese remainder theorem. This
covers all 26³ coefficient triples per pair without checking every triple
against every edge.

The cycle equations admit 1,046,656 labelled schedules. Requiring distinct
ranks for different letters on each side of a connected component leaves
2,712 schedules across 36 period pairs. The graph has five components with
9, 7, 4, 4 and 3 vertices. For every surviving schedule, exact recursive
packing finds component translations that avoid rank collisions on both
sides simultaneously. All 2,712 therefore admit two complete alphabets.
Each returned reading matches the public fragments and re-encrypts all 97
ciphertext letters.

A first enumerated witness has q=2, r=9, a=19, b=22 and d=14.

```
plaintext alphabet   EAHSDNLFGJTCRMPQOUBVIWXKYZ
ciphertext alphabet  KABCVDGERHMTILJOYSQNZPUFWX
reading              QJBFLLAYEXIBBPKHRDLMIEASTNORTHEASTVXLEBYLUAGJWEFXLACGHGYORIQFBGBERLINCLOCKLWNFRYWUUEBVYAZVWKVVFRD
```

The program fills unobserved alphabet letters in alphabetical order after
finding the first component placement. This is an explicit compatibility
witness. Its hidden-site trigram score is −349.822 under the existing language
model. This score evaluates that arbitrary completion and provides no
optimized bound on the family. Its text provides no evidence of an English
K4 reading.

## Remaining freedom

The clues involve only thirteen different plaintext letters and fourteen
different ciphertext letters. Even after fixing a schedule and a component
placement, permuting unused letters gives 13! × 12! complete alphabet pairs.
Those assignments preserve all public equations and can alter unknown
plaintext letters. Additional component placements add further freedom.

Schedules with q=12 and r between 67 and 70 account for 1,644 of the 2,712
fits. The second counter increments once, inside the second public fragment,
and has no increment in the first. This aligns extra freedom with the
placement of the clues. Shorter pairs also survive, including (2,9), so
that concentration alone does not explain every fit. A calibration must
repeat the entire period-pair search and alphabet completion on controls
before treating the surviving counts as evidence.

Run `python3 experiments/two_carry_wheels.py`.
[Solver and round trips](../experiments/two_carry_wheels.py)

## One shuffled inscription

A diagnostic permutes all 97 ciphertext letters using `Random(15013).sample`
and repeats the entire 4,753-pair search. It gives 4,291,924 cycle-consistent
schedules and 1,514,808 schedules that are injective within each component,
spanning 4,088 period pairs. K4 gives 2,712 such schedules on 36 pairs.
The diagnostic took about 104 seconds on this run. The shuffled schedules
have not been tested for simultaneous alphabet packing. A single sample
cannot estimate a null distribution or assign statistical significance.
It demonstrates that the necessary conditions can be satisfied abundantly
by an inventory-preserving shuffle.

Run `python3 experiments/two_carry_shuffle.py` to reproduce this diagnostic.
