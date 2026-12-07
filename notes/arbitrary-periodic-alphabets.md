# Periodic keys with arbitrary alphabets

Stage 60 classifies compatibility with all 24 public K4 letters for direct
periodic additive ciphers of lengths 1 through 26. Both rank alphabets may
be arbitrary permutations of A–Z; no keyword catalogue is imposed. A length
p means the key repeats after p positions; its fundamental period may divide
p. The classification concerns these admissible key lengths.

The complete feasible list is **8, 13, 16, 19, 20, 23, 24 and 26**. Every
other period has a verified rank-collision certificate. Each feasible
period has two full alphabets and a numerical key that decrypt all 97
letters consistently with the public observations. These constructed
readings are feasibility witnesses, not recovered K4 plaintext. No language
objective is evaluated.

## Four observations exclude four more periods

Write A(x) and B(x) for plaintext and ciphertext ranks, and K(t) for the
key at zero-based phase t. Every observed position i supplies

```
B(C_i) - A(P_i) - K((i-1) mod p) = 0 mod 26.
```

Positions 28 and 66 both map R to P, forcing their key values equal.
For p = 11 or 22, position 22 shares its phase with position 66, while
position 72 shares its phase with position 28. Yet positions 22 and 72
map different plaintext letters E and O to the same ciphertext letter F.
Equal shifts would require A(E) = A(O), contradicting a rank permutation.

For p = 12 or 18, position 28 shares its phase with position 64, while
position 66 shares its phase with position 30. The equal shifts now act
on B and H, both mapping to N. Thus A(B) = A(H), also impossible.

The corresponding signed sums of observation equations are

| Period | Signed positions | Result |
| --- | --- | --- |
| 11, 22 | −22 −28 +66 +72 | A(E) − A(O) = 0 |
| 12, 18 | +28 +30 −64 −66 | A(B) − A(H) = 0 |

All other symbol ranks and key variables cancel over the integers, so
these identities hold modulo 26 without division. They explain exclusions
that the single-phase bijection check in Stage 54 could not detect. They
apply to alphabets outside that stage's catalogue.

## Complete finite classification

For each period, the program constructs the homogeneous observation matrix
with 26 plaintext-rank variables, 26 ciphertext-rank variables and p key
variables. It asks whether the difference between two distinct ranks on
the same side belongs to the row space over both F2 and F13. The Chinese
remainder theorem combines the two sets of observation weights into a
certificate modulo 26. A separate verifier multiplies the original rows
by those weights and checks the claimed collision directly.

A failed collision search alone would establish nothing about feasibility.
For each remaining period, a SAT model instead constructs a witness:
observed ranks are all different on each alphabet side, and all observed
additive equations hold modulo 26. Unobserved alphabet entries receive the
unused ranks. Unobserved key phases may take any value. The verifier then
checks both complete permutations, every public letter and re-encryption
of the full 97-letter ciphertext. Thus each of the 26 periods has either a
checkable impossibility certificate or a constructive feasibility witness.

The SAT encoding uses one-hot values, pairwise implications for each
addition, and sequential cardinality constraints. It fixes one observed
rank in each alphabet to zero, using the independent translation freedoms.
This does not change feasibility: translate the key by the difference of
the two alphabet translations. Witness generation uses the optional
`python-sat` package and its CaDiCaL 1.9.5 backend. Checking the retained
witnesses and certificates needs only the Python standard library.

## Distinct key entries at period 19

Stage 56 showed that period 19 was the only length at most 26 not excluded
by its necessary conditions for a key with distinct numerical entries.
The new artifact supplies a period-19 witness with all 19 entries distinct,
including the unobserved phases. This proves compatibility with the public
letters for arbitrary alphabets. Stage 54's exclusion of period 19 inside
its fixed keyword catalogue remains valid; it cannot be generalized to
all alphabets.

## Validation and interpretation

Tests check all 26 saved classifications, the four new integer identities,
rejection of damaged certificates and a duplicated key entry, and eight
independently encrypted controls with all 97 plaintext letters observed.
The controls include each newly excluded period: they confirm that the
exclusions arise from K4's observations rather than an unconditional
restriction in the model. An optional SAT test generates and verifies a
fresh period-19 distinct-key witness.

The result narrows a specific architectural question. It does not favor
arbitrary alphabets as Sanborn's method or assign probability to the eight
remaining periods. The constructed alphabets have no independent keying
rationale, and matching the known letters supplies no evidence for their
unpublished letters. Transposition, changing alphabets, and nonperiodic
key schedules lie outside the model.

```
python3 experiments/arbitrary_periodic_alphabets.py --save-results data/arbitrary-periodic-alphabets.json
python3 -m unittest discover -s experiments -p test_arbitrary_periodic_alphabets.py
```

[Certificate and witness code](../experiments/arbitrary_periodic_alphabets.py)
· [Tests](../experiments/test_arbitrary_periodic_alphabets.py)
· [Complete artifact](../data/arbitrary-periodic-alphabets.json)
· [Catalogue census](periodic-keyword-alphabets.md)
· [Distinct-key obstruction](permutation-periodic-key.md)
