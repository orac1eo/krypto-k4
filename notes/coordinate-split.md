# Separately routed alphabet coordinates

Stage 76 excludes a two-coordinate construction for each of five fixed
column routes, **regardless of the row route or either alphabet**. Five
three-observation capacity certificates decide the entire proposed scope.
No SAT solver, key enumeration or language score is needed for K4.

## Frozen architecture

Assign the 26 letters bijectively to a 2-by-13 rectangle A. Split each
plaintext letter into its row bit and column value. Permute the two streams
separately, then combine their coordinates and look up a letter in another
arbitrary 2-by-13 rectangle B. With zero-based positions and source-at-output
permutations R and S:

```
B(C[j]) = (row(A(P[R[j]])), column(A(P[S[j]]))).
```

Both coordinate streams can be restored through their inverse permutations,
so this is an invertible cipher on all 26 letters. The product decomposition
26 = 2 × 13 permits fractionation without a spare symbol or a 25-letter
output restriction. It does not justify treating mixed-radix digits as
interchangeable: a 13-valued column cannot simply become a row bit.

Before evaluating the capacity test, the proposed route set was fixed as:
identity; ragged worksheet turns 42 then 14; their inverse; ragged turns
14 then 42; and their inverse. A turn fills rows left to right, reads each
column upwards, and skips unoccupied cells. The second turn operates on
the packed output of the first. Every route is a permutation of 97 positions.
The artifact retains all five complete mappings and their canonical JSON
SHA-256 hashes. No route was added after inspecting the certificates.

K3's published worksheets support the column-reading operation and the two
widths. Applying them to a ragged 97-cell text is an explicit extension.
Splitting the coordinates is a separate conjecture, not a claim about
Sanborn's construction. [Worksheet sources](k3-sources.md) ·
[Sanborn's presentation, page 13](https://assets.ctfassets.net/5pl1svt61ugb/5YEXFfR2IAeNUNtpvAMuTm/5ca7a8c7dd2a8b9fe2aeaec8c8f6c8ed/BTD6_Sanborn_Slides.pdf#page=13)

The initial scope has 25 ordered route pairs. Five diagonal pairs reduce
to a whole-letter route followed by a fixed substitution. The remaining
20 split the two coordinates. Earlier whole-letter route tests and
27-cell Trifid regrouping do not include this construction.
[Earlier routes](route-transfer.md) · [Trifid scope](fractionation.md)

## A column can hold only two distinct letters

Suppose the same known plaintext letter occurs at positions i1, i2 and i3.
Its column coordinate is fixed. Under column route S, the ciphertext
letters at destinations S-inverse(i1), S-inverse(i2) and S-inverse(i3)
therefore occupy the same column in B. That column has only two cells.
Three distinct ciphertext letters contradict bijectivity of B.

This proof does not mention R. It applies to every permutation of the row
stream, including routes outside the proposed five. Nor does it assume
numerical ranks, a keyword alphabet, a starting coordinate or English text.

All positions in the following table are one-based:

| Column route | Plaintext positions | Repeated letter | Ciphertext destinations | Ciphertext letters |
|---|---|---|---|---|
| Identity | 22, 31, 65 | E | 22, 31, 65 | F, G, Y |
| 42 then 14 | 22, 31, 65 | E | 3, 30, 10 | K, N, H |
| Inverse of 42 then 14 | 22, 31, 65 | E | 80, 24, 76 | X, R, G |
| 14 then 42 | 25, 29, 34 | T | 80, 15, 93 | X, O, E |
| Inverse of 14 then 42 | 22, 31, 65 | E | 84, 42, 32 | D, Q, K |

Every row supplies three distinct symbols. Consequently all five choices
for S fail for arbitrary A, B and R. Swapping the names of the two
coordinates gives the equivalent 13-by-2 formulation; the restricted route
must still act on the 13-valued coordinate. This does not exclude arbitrary
routes for both streams, a larger coordinate alphabet, changing rectangles,
or a different fractionation operation.

## Verification and controls

A certificate verifier checks the three plaintext observations against the
source, checks their ciphertext destinations directly against the retained
permutation, and checks the three distinct ciphertext symbols. It does not
reuse the certificate-search routine. A separate worksheet implementation
with literal rows reproduces the two composed mappings. Altering a saved
certificate is rejected.

Twenty positive controls use the first 97 letters of the published K3 text,
all off-diagonal route pairs, and seeded random input/output rectangles.
The control encoder explicitly splits addresses, permutes lists, and combines
cells. All 20 controls pass the capacity test and decrypt to the complete
planted text. Only the same 24 plaintext positions are disclosed to the
capacity check. These controls verify mechanics and absence of false
rejection; they do not recover unknown rectangles or test blind English
recovery.

A separate 2-by-3 example exhausts all 720 input rectangles and all 720
output rectangles for fixed distinct coordinate routes. It finds compatible
keys for a planted ciphertext and none for a ciphertext carrying the
three-symbol capacity obstruction. The test uses literal cell calculations
rather than the main encoder for this exhaustive comparison.

All three focused tests pass. The artifact binds the inscription, K3 control
text, implementation and both route-source files. The conditional SAT branch
in the proposal was unnecessary because every frozen column route already
has a short certificate.

```
python3 experiments/coordinate_split.py --save-results data/coordinate-split.json
python3 -m unittest discover -s experiments -p test_coordinate_split.py
```

[Certificate implementation](../experiments/coordinate_split.py) ·
[Literal controls and tests](../experiments/test_coordinate_split.py) ·
[Mappings, certificates and controls](../data/coordinate-split.json)
