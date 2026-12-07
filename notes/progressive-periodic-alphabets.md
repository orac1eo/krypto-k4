# A short primer with a progressive shift

Stage 64 classifies a periodic primer with one additional shift per cycle:

```
rank_C(C_i) - rank_P(P_i)
    = key[(i-1) mod p] + d * floor((i-1)/p) mod 26.
```

The plaintext and ciphertext rank alphabets are arbitrary permutations.
The primer length p ranges from 1 through 26, and the drift d ranges from
0 through 25. Exactly **402 of these 676 labelled settings are feasible**
under the 24 public K4 observations. The other **274 have independently
checkable exclusion certificates**. There are no unresolved settings.

The exact minimum feasible primer length is **five**. This does not mean
that K4 fits a five-position repeating key. The progressive shift changes
the key after each primer cycle, and the constructed alphabet orders have
no independent keying rationale. No candidate reading is identified as
the K4 plaintext.

## Primer length and actual repetition

Let s(i) = key[i mod p] + d floor(i/p), with i starting from zero. Then

```
s(i + p) = s(i) + d mod 26.
```

Consequently p×26/gcd(d,26) is a guaranteed period of the numerical shift
sequence. Its fundamental period may be smaller, depending on the primer.
For a five-entry primer, drift 1 gives a guaranteed period of 130 and drift
2 gives 65. Neither example is an ordinary period-five cipher.

A short description of a schedule therefore need not imply a short
repetition period. Stage 60's ordinary periodic exclusions remain valid;
this experiment changes the schedule rather than overturning them. The
earlier advancing-wheel models used a linear index term and carry terms
with fixed numerical coefficients. Here every primer slot is an independent
unknown, so this is a distinct construction.

## Four drift classes instead of 26

For any unit u modulo 26, multiply every plaintext rank, ciphertext rank,
primer entry and drift by u. A unit permutes the residues, so both scaled
rank alphabets remain permutations. The same full plaintext and ciphertext
still satisfy the equation.

Two drift values belong to the same unit-multiplication orbit exactly when
they have the same greatest common divisor with 26. The four orbits are

| Representative | Drift values |
| --- | --- |
| 0 | 0 |
| 1 | odd residues other than 13 |
| 2 | nonzero even residues |
| 13 | 13 |

Only 26×4 = **104 canonical settings** need separate construction or
exclusion. The artifact expands them back to all 676 labels and verifies
every scaled witness and every exclusion directly. No outcome is inferred
merely from a solver status or an unverified symmetry assertion.

This reduction uses closure of arbitrary rank permutations under unit
scaling. The fixed keyword catalogue is not assumed to have that closure.
A later catalogue search must check its actual transformed alphabets or
retain the individual drift values; it cannot inherit this quotient.

## Exact classification

| Primer lengths | Feasible drifts |
| --- | --- |
| 1, 2, 3, 4, 6, 7, 9, 14, 21 | none |
| 5, 11, 12, 17, 18, 22, 25 | all except 0 and 13 |
| 10, 15 | all except 0 |
| 19 | 0 and 13 |
| 8, 13, 16, 20, 23, 24, 26 | all 26 residues |

Each observation gives the same rank-and-primer row used in Stage 60, but
now has the known right-hand side d floor((i−1)/p). Exact elimination over
F2 and F13 yields either an inconsistent linear combination or a forced
equality between two distinct alphabet ranks. In the second case, the
Chinese remainder theorem combines the field weights into a certificate
modulo 26. The verifier reconstructs the observation rows and checks the
weighted left and right sides directly.

When no such certificate is found, bounded SAT constructs complete rank
assignments and a primer. All-different constraints enforce injective
observed ranks, and unused ranks complete the two alphabets. Direct
verification checks the permutations, all public letters and all 97
re-encrypted ciphertext letters. Thus absence of a linear obstruction is
never treated as proof of feasibility by itself.

All 50 canonical settings that passed the linear checks produced witnesses
within the fixed 10,000-conflict limit per case. The other 54 canonical
settings have certificates. Expanded by the unit symmetry, these give the
402 witnesses and 274 exclusions above. The full run took 7.942 seconds.

Witness generation uses optional `python-sat` with CaDiCaL 1.9.5. Saved
witnesses and certificates require only the Python standard library to
verify. A timeout or negative SAT answer without a certificate would be
reported as unresolved; neither occurred in this run.

## How drift changes the short identities

The Stage 60 identities now equate rank differences to multiples of drift:

| Primer length | Signed observations | Consequence modulo 26 |
| --- | --- | --- |
| 11 | −22 −28 +66 +72 | rank_P(E) − rank_P(O) = 8d |
| 22 | −22 −28 +66 +72 | rank_P(E) − rank_P(O) = 4d |
| 12 | +28 +30 −64 −66 | rank_P(B) − rank_P(H) = −6d |
| 18 | +28 +30 −64 −66 | rank_P(B) − rank_P(H) = −4d |

These equations still contradict rank injectivity for d = 0 or 13. Other
drifts allow nonzero differences, and the complete witnesses show that
the remaining constraints can also be satisfied.

Positions 28 and 66 both map R to P. When p divides their separation 38,
they share a primer slot and require (38/p)d = 0 modulo 26. In particular,
p = 19 permits only d = 0 or 13, exactly as the classification records.
This illustrates why an additional parameter does not erase every old
constraint.

## Validation and limits

Five tests verify all 676 retained outcomes, every unit orbit and scaled
witness, agreement with Stage 60 at zero drift, and rejection of altered
certificates or primers. Seven independently encrypted full-observation
controls include five-entry primers with drifts 1, 2 and 13, as well as
short lengths excluded for K4. They confirm that the exclusions depend on
the observed K4 letters. Tests also check the guaranteed schedule period.
An optional SAT test reconstructs minimum-length witnesses at drifts 1 and
2.

This stage searches no keyword catalogue and applies no language objective.
The witness alphabets are unconstrained permutations chosen to satisfy
public observations. A shorter primer alone does not make such a complete
construction economical or historically plausible. The useful result is
an exact boundary for a new schedule family and a verified symmetry that
reduces its analysis; it does not establish any unpublished K4 letter.

```
python3 experiments/progressive_periodic_alphabets.py --save-results data/progressive-periodic-alphabets.json
python3 -m unittest discover -s experiments -p test_progressive_periodic_alphabets.py
```

[Experiment](../experiments/progressive_periodic_alphabets.py)
· [Tests](../experiments/test_progressive_periodic_alphabets.py)
· [All certificates and witnesses](../data/progressive-periodic-alphabets.json)
· [Ordinary periodic classification](arbitrary-periodic-alphabets.md)
