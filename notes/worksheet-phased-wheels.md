# Independently phased carry clocks around two worksheet turns

The two K3 worksheet widths introduce a route that can change which
ciphertext letters correspond to the K4 clues. We tested both width
orders, 42 then 14 and 14 then 42, on 97 letters, closing up empty cells
after each turn. Substitution can precede the two turns or follow them.
The plaintext rank alphabet is ordinary A–Z or KRYPTOS. The ciphertext
alphabet is an unrestricted permutation.

The numerical shift is

```
a*i + b*floor((i+u)/q) + d*floor((i+v)/r) + c  (mod 26).
```

All coefficients and the constant are free. The two positive integer
periods and their phases are independent. When substitution occurs first,
i is the zero-based plaintext position. When the route occurs first,
i is the zero-based ciphertext position. The route implementation maps
an output position to its input position; the experiment inverts it to
locate each public plaintext letter in the observed ciphertext.

Both width orders map the 24 known plaintext positions onto 17 distinct
ciphertext letters. The seven repeated-cipher comparisons eliminate the
unknown ciphertext ranks and the constant c, leaving linear equations
in a, b and d for each pair of carry vectors. We reuse the independent
field-equation solver from Stage 34 without changing its source.

| Width order | Substitution order | Plaintext alphabet | Rejected modulo 2 | Rejected modulo 13 after passing 2 | Consistent |
| --- | --- | --- | ---: | ---: | ---: |
| 42, 14 | Before turns | A–Z | 2,856,424 | 27,177 | 0 |
| 42, 14 | Before turns | KRYPTOS | 2,869,773 | 13,828 | 0 |
| 42, 14 | After turns | A–Z | 2,793,414 | 90,187 | 0 |
| 42, 14 | After turns | KRYPTOS | 2,840,238 | 43,363 | 0 |
| 14, 42 | Before turns | A–Z | 2,880,903 | 2,698 | 0 |
| 14, 42 | Before turns | KRYPTOS | 2,765,733 | 117,868 | 0 |
| 14, 42 | After turns | A–Z | 2,840,091 | 43,510 | 0 |
| 14, 42 | After turns | KRYPTOS | 2,881,475 | 2,126 | 0 |

Every row covers 2,883,601 unordered pairs of the 2,401 distinct full
97-position carry vectors. Larger periods have at most one carry inside
the message and are already represented by period 97. The constant
absorbs full turns in either initial phase. Thus the exclusion covers all
positive periods and phases within this model. No case satisfies even
the linear comparisons, so ciphertext-alphabet injectivity cannot rescue
one of these settings.

This extends the two-counter test to two specific ragged worksheet routes.
It leaves other routes, arbitrary plaintext alphabets and additional state
variables outside the exclusion. The historical widths motivate the tested
routes but do not establish that K4 uses them.

Run `python3 experiments/worksheet_phased_wheels.py`. It compiles the
existing C++ audit once, then supplies the four route/order equation sets.
A planted control constructs each worksheet from literal rows, advances
the two clocks incrementally with nonzero phases, and uses nonunit shift
coefficients and a nonzero constant. For both rank alphabets and operation
orders, the recovered observation coordinates satisfy every planted
shift and repeated-cipher equation. [Runner](../experiments/worksheet_phased_wheels.py)
· [Independent planted control](../experiments/test_worksheet_phased_wheels.py)
· [Field solver and full-phase domain](phased-keyword-wheels.md#independent-field-equation-audit)
