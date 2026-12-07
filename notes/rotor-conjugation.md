# An arbitrary rotor wiring under a moving coordinate system

A different way to combine a clock with a substitution is to rotate the
input coordinates before a fixed wiring and undo that rotation afterward.
In numerical letter ranks, test

```
s[i] = a*i + b*floor((i+offset)/q)  (mod 26)
C[i] = pi(P[i] + s[i]) - s[i]      (mod 26).
```

Here pi is any permutation of the 26 ranks. This is conjugation of a fixed
permutation by a position-dependent shift. A nonlinear wiring generally
does not commute with rotation, so the effective substitution changes with
the clock. The mathematical construction models one advancing rotor. It
is a research hypothesis without evidence that Sanborn used a rotor.

Plaintext and ciphertext ranks independently use the ordinary or KRYPTOS
alphabet, giving four conventions. Both clock coefficients range over all
26 residues. Every positive period and phase is represented by the 2,401
full 97-position carry vectors established in the phased-wheel experiment.
A constant added to s is absorbed by replacing pi(x) with pi(x+c)−c, which
is another unrestricted permutation. No separate constant search is needed.

Each public letter constrains one wire

```
pi(P[i] + s[i]) = C[i] + s[i]  (mod 26).
```

Repeated inputs must require the same output, and distinct inputs must
require distinct outputs. These conditions exactly characterize completion
of the observed wiring to a full permutation. Any consistent partial
bijection can be completed on the unused contacts. Checking them therefore
covers every possible rotor wiring without enumerating 26! permutations.

All 6,492,304 labelled settings conflict with the public letters. There
are zero surviving partial wirings across the four rank conventions, every
carry vector and every coefficient pair. Consequently this entire specified
single-rotor construction is excluded. The result leaves multiple rotors,
other stepping rules, changing wirings and other rank alphabets open.

The Python implementation independently checks each native survivor and
would report the exact forced plaintext mask. An unobserved wire leaves
a question mark unless only one contact remains unassigned. The full K4
run has no survivors, so it supplies no candidate plaintext.

Run `python3 experiments/rotor_conjugation.py`. A C++17 compiler is required;
the native executable is built in a temporary directory. Three tests check
an independently encoded random rotor with incremental clock updates,
nonunit coefficients and an initial shift, both kinds of partial-bijection
conflict, and the last unassigned contact. On the small complete phase
domain, native results agree with an independent Python enumeration of
every coefficient pair and rank convention.
[Python model and verification](../experiments/rotor_conjugation.py)
· [Native enumeration](../experiments/rotor_conjugation.cpp)
· [Tests](../experiments/test_rotor_conjugation.py)
· [Complete carry-vector coverage](phased-keyword-wheels.md)
