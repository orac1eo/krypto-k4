# Two periodic layers with an intermediate alphabet conversion

## Prespecified scope

Let R map ciphertext position j to its plaintext source. Test

```
C_rank[j] = F(s * P_rank[R[j]] + U[R[j] mod p]) + V[j mod q] (mod 26).
```

The fixed permutation F converts ordinary alphabet ranks to KRYPTOS ranks,
or the inverse conversion. The outer plaintext and ciphertext alphabets
independently use ordinary or KRYPTOS ranks; s is either sign. The two key
periods independently range over 4, 5, 6 and 7. Routes are the two K3
worksheet orders and the width-12 ragged spiral specified in Stage 42.
This freezes 768 labelled settings before examining outcomes. No arbitrary
intermediate alphabet, keyword filter or score is introduced.

The conversion is inside the first keyed translation. It is not merely an
outer alphabet relabeling: its shifted forms generally do not commute
with translations. No constant-transfer gauge between U and V is assumed.
Every value of both periodic keys remains allowed, including zero.

For observations sharing a V phase, eliminate V by subtraction. Each
resulting constraint relates two U slots through a permutation of their
26 values, since F is bijective. Same-slot relations become unary tests.
In each connected component of the U-slot graph, enumerate all 26 values
at one root and propagate every edge; reject inconsistent paths and unary
constraints. This exactly enumerates the component, without general
Cartesian backtracking. Independent components multiply their solution
counts. Unobserved V slots each contribute another factor of 26. Report
complete key assignments, not distinct encryption functions, because
nonlinear key equivalences have not been quotiented.

## Results

All 768 settings fail the complete 24-letter observation system. Every
U-slot graph is connected, so the full exclusion required exactly 26 root
values per setting, or 19,968 root probes. No key tuple was omitted or
sampled. First-fragment checks provide a useful difference from the
shared-coordinate model:

| Route | Settings | Fits EASTNORTHEAST | Fits both fragments |
| --- | ---: | ---: | ---: |
| K3 widths 42→14 | 256 | 3 | 0 |
| K3 widths 14→42 | 256 | 7 | 0 |
| Ragged width-12 spiral | 256 | 22 | 0 |
| Total | 768 | 32 | 0 |

The first-fragment fits have between one and 52 complete component-key
assignments, including any unobserved second-key slots. All 32 are
rejected once BERLINCLOCK is also imposed. The final graph records retain
every connected component and its empty assignment list. No candidate
plaintext survives this experiment.

For either conversion, direct enumeration shows that
F(x+t)-F(x) is independent of x only when t=0. Thus neither conversion
permits a nonzero universal additive key-transfer gauge. This does not
rule out equivalences for a particular finite set of observations.
The construction genuinely permits noncommuting keyed layers; changing
only the outer rank alphabet cannot generally absorb F inside a varying
translation. Some special keys can still coincide with simpler models.

Three tests compare all returned keys with exhaustive raw-key enumeration
in 60 small systems over moduli 2, 3 and 4, independently encrypt physical
letters through both intermediate alphabets and literal routes, and check
the absence of a nonzero translation gauge. The physical-letter plants
cover all three routes, both conversions and all eight outer conventions.
The complete K4 scan, including first-fragment diagnostics, took about
0.65 seconds in the saved run on the available machine.

The exclusion retains the three routes, short periods and two fixed
conversions. It does not exclude arbitrary intermediate alphabets, other
routes, longer keys, multiple additional layers or an unknown nonlinear
conversion. The constructions are hypotheses motivated by composition,
not evidence that Sanborn used this algorithm.

Run `python3 experiments/mixed_alphabet_layers.py --save-results data/mixed-alphabet-layers.json`.
[Exact permutation-constraint solver](../experiments/mixed_alphabet_layers.py)
· [Full case records](../data/mixed-alphabet-layers.json)
· [Independent controls](../experiments/test_mixed_alphabet_layers.py)
· [Shared-coordinate predecessor](interleaved-periodic-keys.md)
