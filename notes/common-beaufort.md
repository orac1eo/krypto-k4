# Beaufort with one unknown alphabet

Stage 62 classifies the standard Beaufort rule

```
rank(P_i) + rank(C_i) = key[(i-1) mod p] mod 26
```

for a single arbitrary rank alphabet and key lengths 1 through 26.
Exactly **23 and 26** admit all 24 public K4 observations. Length p means
that the key repeats after p positions; its fundamental period may divide
p. This is a feasibility result, not a claim about Sanborn's method.

The distinction from ordinary addition is structural. A translation that
fixes one letter must fix every letter. A Beaufort phase is a reflection:
it can fix a letter while exchanging others. The repository already
[excluded all lengths through 26 for common-alphabet addition](material-clue.md).
That existing exclusion cannot be transferred to Beaufort.

## Short exclusions and constructive boundary

Every excluded length has a modular rank-collision certificate formed by
combining the original observation equations. The verifier checks the
weighted sum directly modulo 26. The certificates cover all 24 excluded
lengths without trusting a SAT solver's negative answer.

The six otherwise feasible lengths from Stage 60 have these certificates:

| Length | Signed observation positions | Forced collision |
| --- | --- | --- |
| 8, 16, 24 | +23 −71 | rank(A) = rank(Z) |
| 13 | +30 −69 | rank(H) = rank(T) |
| 19 | −26 +64 | rank(B) = rank(Q) |
| 20 | −24 +29 +64 −69 | rank(B) = rank(S) |

For example, position 23 maps A to L, while position 71 maps L to Z.
At lengths 8, 16 or 24 these positions share a phase. A Beaufort phase
is an involution, so A→L requires L→A, contradicting L→Z. The four-position
identity at length 20 additionally uses cancellation across phases.

For lengths 23 and 26, bounded SAT construction returns a complete alphabet
and numerical key. Direct verification checks the rank permutation,
all 24 observations and re-encryption of the full 97-letter reading.
These arbitrary constructed readings have no claim to be the K4 message.
Thus length 23 is the exact minimum for this common-alphabet Beaufort
model under the public observations.

Witness generation uses optional `python-sat` with CaDiCaL 1.9.5 and a
10,000-conflict limit per witness. Checking the retained classifications
requires only the standard library. A single alphabet rotation is fixed
in the SAT construction; adding twice that rotation to the key preserves
the Beaufort equations.

## Frozen keyword catalogue

The next restriction uses precisely the 77,744 alphabet labels from Stage
54, preserving its vocabulary, construction recipes, order and digest.
Every alphabet is tested directly against the Beaufort equations at both
feasible lengths. There are no length-23 survivors and **1,270 length-26
survivors**, including both labels in each of 635 reversal pairs.
The three unobserved key phases are 8, 9 and 10, counting from zero.

All **22,321,520** remaining numerical key completions are optimized under
the unchanged fourgram objective, excluding windows entirely inside the
public fragments. No labels are dropped or screened by their score. The
existing Stage 55 dynamic-programming engine finds an exact optimum for
each alphabet. Its additive representation uses the chosen alphabet for
plaintext and its full reversal for ciphertext. If b is the Beaufort key
value, the corresponding additive key is 25−b modulo 26. The verifier
converts the returned key back and checks the original Beaufort equation
at every position, then independently rescores the reading in Python.

The best score is **−246253**, with catalogue ID 72,628 and the forward
UNREASONABLE/KRYPTOS alphabet:

```
UNREASOBLKYPTCDFGHIJMQVWXZ
```

Its reading is

```
QOSGJBTPVWUUOLXVQIUDNEASTNORTHEASTOREVILPKLRATZJFEVEISDANKCZPZJBERLINCLOCKFHMCRFRZOZINEDKLKCNQUES
```

It is incoherent. Short word-like fragments arise under an objective that
rewards English fourgrams and do not establish new plaintext. The result
is exact optimization of this finite catalogue family, not a proof that
no meaningful lower-scoring reading exists. This family is a subset of
the larger Stage 54 independent-alphabet period-26 census; the completion
counts must not be added as disjoint coverage.

The measured native batch took 3.735 seconds; preparation, classification,
optimization and verification together took 8.383 seconds. Every optimum
is retained, including its alphabet, recipe, numerical keys in both
conventions, assignment index and score. Ties follow catalogue ID and then
the additive engine's numerical assignment index. Consequently, a tied
completion need not minimize the converted Beaufort key lexicographically.

## Verification

Four tests verify the complete saved classification, all 1,270 completed
readings and scores, reciprocity certificates, rejection of altered
certificates and keys, and eight independently encrypted controls with
all 97 plaintext letters observed. Optional SAT checks reconstruct the two
feasibility witnesses. The controls test the cipher and certificate
mechanics, not recovery of unknown English.

```
python3 experiments/common_beaufort.py --save-results data/common-beaufort.json
python3 -m unittest discover -s experiments -p test_common_beaufort.py
```

The generator needs `python-sat` and a C++17 compiler for exact completion.
The saved artifacts remain independently checkable without either.

[Experiment](../experiments/common_beaufort.py)
· [Tests](../experiments/test_common_beaufort.py)
· [All certificates, witnesses and optima](../data/common-beaufort.json)
· [Arbitrary independent alphabets](arbitrary-periodic-alphabets.md)
· [Exact completion engine](period24-keyword-completion.md)
