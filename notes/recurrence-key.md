# A key with persistent state and ciphertext feedback

A short internal state could produce a nonperiodic key while remaining
practical to calculate by hand. We tested the affine rule

```
k[t] = b + a[1] k[t-1] + ... + a[d] k[t-d] + f C[t-1]  (mod 26)
```

Here C is the numerical rank of the preceding ciphertext letter in the
ciphertext alphabet. Every coefficient, the constant b, and every initial
state value are unrestricted. Plaintext and ciphertext independently use
ordinary or KRYPTOS ranks, with either k = C − P or k = C + P. The feedback
coefficient f can be zero, so the family includes autonomous recurrences.
There is one fixed rule for the entire inscription, with no transposition
or resets. Multiple state values and arbitrary ciphertext feedback extend
the earlier fixed-coefficient autokey experiments. [Previous recurrence tests](running-keys.md)

The public fragments supply exact key values at 24 positions. Every known
key window of length d+1 produces a linear equation in b, the d recurrence
coefficients and f. We reuse the Hill experiment’s prime-field solver modulo 2 and 13,
then combine solutions modulo 26. This avoids dividing by nonunits modulo
26. A contradictory local equation rules out every initial state, including
states that could have occurred before the first fragment.

| Rank alphabets | First locally feasible order with feedback | Complete local equations at that order |
| --- | ---: | ---: |
| Ordinary on both sides, either sign | 9 | 6 |
| Other three alphabet pairs, either sign | 8 | 8 |

Thus every tested ciphertext-feedback recurrence of order 1 through 7 is
excluded. The ordinary-alphabet pair is also excluded at order 8. At the
first feasible order there are more coefficients than equations. Local
feasibility leaves the 29-letter gap between the fragments untested and
does not establish a global key or a plaintext candidate. Earlier work imposes stronger global constraints on autonomous recurrences.

Run `python3 experiments/recurrence_key.py`. A planted second-order key
with nonzero ciphertext feedback passes the local solver at the same two
fragment spans. A regression equation that
is soluble modulo 13 and impossible modulo 2 checks the composite-modulus
handling. [Implementation](../experiments/recurrence_key.py)
