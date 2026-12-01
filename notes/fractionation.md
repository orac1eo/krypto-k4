# Trifid with independently chosen cubes

Trifid assigns a three-digit base-three address to each of 27 symbols.
Within a block, write the three coordinate rows of the plaintext, read the
rows successively and regroup their digits in threes. The conventional
cipher uses the same cube to look up both plaintext and ciphertext.
Rondeau excluded every such cube at periods 2–97 and every tested alignment.
K4 also uses all 26 ciphertext letters, which rules out a literal single
25-symbol Bifid output square. [ACA worked example](https://www.cryptogram.org/downloads/aca.info/ciphers/Trifid.pdf)
· [Rondeau, short periods](https://alexisrondeau.me/k4/exp/0040-trifid-free-cubes-by-constraint-propagation-rerun/)
· [Rondeau, long periods](https://alexisrondeau.me/k4/exp/0185-trifid-free-cubes-above-period-15/)

We allowed two independent bijections between A–Z plus one spare symbol
and the 27 addresses. This amounts to adding an arbitrary monoalphabetic
substitution after conventional Trifid. Blocks start at letter 1. We tested
every width 1–97, with the final block shortened to its actual length and
the coordinate rows read in the same order throughout. Interchanging
the forward and inverse regrouping defines a separate search. All observed
ciphertext letters and all 24 published plaintext positions were enforced.

| Model | Forward periods fitting 22–34 | Forward periods fitting both spans |
| --- | --- | --- |
| Shared cube | 7 | None |
| Independent cubes | 4, 5, 7, 8, 10, 11, 13, 14, 16, 23, 25, 26, 28, 29, 31, 32 | 5, 7, 10, 16, 23, 29 |

Inverse regrouping with independent cubes admits 17 periods: 6, 7, 13,
17, 18, 19, 30, 67, 70, 71, 75, 76, 85, 88, 89, 92 and 93. At every
listed forward and inverse period we constructed complete cubes, decrypted
to 97 letters A–Z and re-encrypted the result. Across the six forward
witnesses, every off-crib position takes at least two different letters.

## What each forward fit predicts

At period 23, position 1 must be E, position 2 must be A, and position
39 must be S. The third letter can only be one of `DFGJMPQUVWXYZ`. These
are exactly the thirteen letters absent from the public cribs. An opening
of EAST would contradict this model. At period 16, position 45 must be T.
All four predictions depend on the period and the two-cube construction.

Write U₁, U₂, U₃ for the three digits of ciphertext symbol U. The table
shows specific ciphertext coordinates from which selected plaintext
letters are reconstructed at period 23.

| Position | Public plaintext | Three ciphertext coordinates |
| ---: | --- | --- |
| 1 | — | O₁, O₃, L₂ |
| 22 | E | O₁, O₃, L₂ |
| 2 | — | O₂, G₁, L₃ |
| 23 | A | O₂, L₁, L₃ |
| 32 | A | Q₃, S₂, Q₁ |
| 27 | O | V₁, K₃, S₂ |
| 72 | O | M₃, K₂, G₁ |

The addresses at 1 and 22 coincide outright. The two As imply L₁ = S₂,
and the two Os imply S₂ = G₁. Hence the addresses at 2 and 23 coincide.
For position 39, its address is (R₁, T₃, S₂), and the known S at 24 has
address (R₁, G₃, Q₂). The repeated Rs at 28/66 and the Ss at 24/33
give T₃ = S₃ = G₃. The Ts at 25/29 and the Es at 31/65 give
S₂ = K₁ = Q₂. The code derives these equalities before assigning any
numerical values to the cubes.

For the third letter, we added each proposed label as an extra crib and
applied the full feasibility test. The 13 named crib letters each lead to
a contradiction. An all-letter witness exists for an unnamed label, and
permuting those 13 labels gives witnesses for every other allowed letter.

## Search and controls

A plaintext coordinate traced through a block identifies one coordinate
of an observed ciphertext symbol. Merge each such pair. Search the values
0, 1 and 2 for coordinate classes occurring more than once, up to a common
permutation of the digit names. After each assignment, find a matching
that places every observed letter of each cube in a distinct allowed cell.
At a leaf, every remaining coordinate variable occurs only once, so the
two matchings specify assignments that satisfy all remaining equations. A
shared cube uses a single matching. Cells still unassigned can receive
the remaining symbols in any order.

With 19 independently shuffled copies of the K4 ciphertext, all 19 admitted
forward periods and 17 admitted at least six. In a planted control, three
independent pairs of random cubes encrypted the first 97 letters of K3
with the actual K4 cribs inserted. All three generating periods
(5, 16 and 23) survived. The searches returned 8, 7 and 8 periods,
respectively. The number of fits on K4 gives little reason to select a
particular period. The predictions above supply independent tests if new
plaintext evidence becomes available.

Run `python3 experiments/fractionation.py` from the repository root.
[Solver and controls](../experiments/fractionation.py)
