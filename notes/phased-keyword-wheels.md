# Arbitrary independent phases for two carry clocks

The previous origin experiments used three specified common starting
counts. This search permits each clock to have its own arbitrary phase.
For zero-based position i, the shift is

```
a*i + b*floor((i+u)/q) + d*floor((i+v)/r) + c  (mod 26),
0 <= u < q, 0 <= v < r.
```

All coefficients and c range freely modulo 26. Both alphabet permutations
come from the same fixed keyword catalogue used in Stage 31, with 77,744
distinct alphabets. The first join actually leaves the ciphertext alphabet
unrestricted, giving a stronger exclusion when no plaintext alphabet fits.

## Coverage of all positive periods and phases

For q from 1 through 97, enumerate every phase u from 0 through q−1 and
construct its full 97-position carry vector. The 4,753 labelled clocks
collapse to 2,401 distinct vectors. A period above 97 can produce at most
one increment within a 97-letter observation. Every possible position of
that increment, and the all-zero vector, already occurs at period 97.
Thus these vectors cover every positive period, including periods beyond
97, with arbitrary phase.

Every unordered pair of full vectors is included, giving 2,883,601 pairs.
Swapping the vectors is equivalent to swapping b and d, which are both
unrestricted. Equal vectors are included. No unit-scaling quotient is used,
since scaling ranks can leave the keyword catalogue.

## Exact cycle constraints and the keyword join

The graph of public plaintext and ciphertext letters has 24 observation
edges, 27 vertices and five connected components. A spanning forest leaves
two fundamental cycle equations. Their coefficients on the linear i term
are 22 and 12 modulo 26. Each carry vector contributes a pair of cycle
coefficients; only 31 distinct pairs occur among the 2,401 vectors.

Solve each ordered pair of these signatures modulo 2 and 13, then combine
all solutions with the Chinese remainder theorem. The 961 ordered cached
systems have 26, 52, 104, 676 or 1,352 solutions each. Weighting by actual
full-vector pairs yields 541,416,850 cycle-consistent coefficient labels.
These labels can include equivalent complete shift sequences.

For repeated ciphertext letters, subtract the required plaintext ranks.
The ten resulting differences depend linearly on a, b and d. Each is a
residue from 0 through 25, so all ten fit exactly in a 50-bit unsigned key.
The C++ loop evaluates every cycle-consistent label and looks up that key
in the catalogue's plaintext signatures. Python generates the equations,
complete coefficient lists and catalogue. The packed key has no collisions
between distinct difference vectors.

The first join returns **zero matches**. No catalogue plaintext alphabet
fits any two-carry schedule with arbitrary independent phases and positive
periods, even when the ciphertext alphabet is unrestricted. The complete
catalogue pair join consequently also has zero matches. A second join is
implemented for positive cases: normalize the derived observed ciphertext
ranks, recover c at the reference letter, and verify all cribs and complete
re-encryption.

This extends the exclusion from selected clock origins to the entire
phase domain of this mathematical family. It retains the fixed keyword
list and keyword-plus-unused-tail construction. Other key phrases,
alphabet generation rules, nonlinear updates and additional counters
remain outside the test.

Run `python3 experiments/phased_keyword_wheels.py`. A C++17 compiler is
required; the executable is built in a temporary directory. The tests
compare the join against direct enumeration of all 26³ coefficient triples
on a small full phase domain, including nonunit coefficients, a reversed
alphabet and a nonzero constant. They also verify that all phases at
periods 98, 137 and 1,000 are represented by the bounded vector set.
[Python orchestration](../experiments/phased_keyword_wheels.py)
· [Exact native join](../experiments/phased_keyword_wheels.cpp)
· [Independent tests](../experiments/test_phased_keyword_wheels.py)
· [Keyword catalogue](keyword-wheels.md)

## Independent field-equation audit

A separate implementation enumerates all full carry vectors directly in
C++ and solves the ten repeated-cipher comparisons as nonhomogeneous
linear equations in a, b and d over the fields modulo 2 and 13. It uses
neither the graph-cycle filter, the CRT coefficient lists, nor the packed
signature join. With the plaintext alphabet fixed in turn to ordinary
A–Z and KRYPTOS, its counts over all 2,883,601 vector pairs are

| Plaintext alphabet | Rejected modulo 2 | Rejected modulo 13 after passing 2 | Consistent |
| --- | ---: | ---: | ---: |
| A–Z | 0 | 2,883,601 | 0 |
| KRYPTOS | 2,881,214 | 2,387 | 0 |

The ordinary-alphabet equations always pass modulo 2, consistent with the
previously recorded parity pattern on the public fragments. This check
uses only the public letters and supplies no new parity claim about the
unknown plaintext. The modulo-13 equations reject every remaining pair.

Run `python3 experiments/phased_alphabet_audit.py`. The runner reads the
repository inscription and generates repeated-letter equations; the native
program independently generates and deduplicates the carry vectors. An
additional regression samples 16 cycle-signature systems with seed 34013
and compares each CRT kernel against all 26³ coefficient triples tested
directly modulo 26. Every set agrees.
[Audit runner](../experiments/phased_alphabet_audit.py)
· [Independent field elimination](../experiments/phased_alphabet_audit.cpp)
