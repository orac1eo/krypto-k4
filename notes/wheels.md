# Two advancing wheels with a shared unknown alphabet

A pair of alphabet wheels can advance continuously and make an extra step
when a counter wraps. We tested the resulting numerical shift

```
R(C[i]) - R(P[i]) = a*i + b*floor((i+offset)/q) + c  (mod 26).
```

Positions i count from zero. R is any permutation of the 26 letter ranks,
shared between plaintext and ciphertext. The coefficients a, b and c are
unrestricted residues modulo 26. We test q from 1 through 97 and every
counter phase offset from zero through q−1. The wheels are a hypothetical
hand procedure. There is no independent evidence that K4 uses them.

All 83,538,728 labelled schedules conflict with the public fragments for
every shared alphabet. The smaller initial range q=1 through 26 also had
zero fits among 6,169,176 schedules. The larger range includes the physical
row widths and clock counts that might motivate a specific carry period.
Equivalent schedules retain their separate labels in these counts.

## How the alphabet can stay completely unknown

A self-map requires zero shift under every bijective alphabet. The known
S at position 33 and K at position 74 are self-maps. The first fixes c once
a, b, q and offset are chosen. The second eliminates incompatible choices.
Their index difference is 41, which is invertible modulo 26. Subtracting
the two equations determines a from b and the carry counts. This leaves
123,578 schedules. Requiring a nonzero shift whenever plaintext
and ciphertext letters differ leaves 71,484.

For each remaining schedule, create a graph whose vertices are letters.
Every observed pair supplies an edge with the required rank difference.
Following edges fixes the ranks within each connected component up to an
additive constant. A contradictory cycle rejects the schedule. Two distinct
letters assigned the same rank within a component also reject it.

For schedules passing those checks, try all translations of each component
so that their rank sets are disjoint. Fixing the translation of the largest
component to zero removes the irrelevant common rotation. Exact recursive
packing then either constructs a permutation or exhausts all assignments.
Letters absent from the observations form singleton components. This
procedure tests arbitrary shared alphabets without enumerating 26! orders.

Run `python3 experiments/wheels.py`. Any returned alphabet is used to decode
all 97 positions and the resulting reading is re-encrypted for comparison
with every ciphertext letter. This search returned no such witness.
[Implementation](../experiments/wheels.py)

The bound assumes a shared alphabet, a fixed direction and coefficients,
and a single carry counter. Independent alphabets, state-dependent steps,
or additional counters require separate experiments.
