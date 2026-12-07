# Reusing exact prime-field elimination

Stage 40 repeatedly reduced the same crib matrix for different alphabet/sign
right-hand sides and individual target rows. The new `PrimeFactor` class
reduces a matrix once over a specified prime field, recording an invertible
row transformation T with R=T A. It exposes rank, consistency, a particular
solution with free coordinates zero, and weights expressing a target row
as a combination of observed rows.

The zero rows of R give all consistency conditions on T b. Reducing a target
against the nonzero rows of R either leaves a nonzero remainder, proving
that the target is outside the row space, or supplies weights w with
w A=target. For a consistent system, the target's value is then w b. This
uses exact modular arithmetic; modulo 26 problems still require both prime
fields 2 and 13. No numerical tolerances or probabilistic ranks are used.

`spiral_periodic_fast.py` applies this factorization to the Stage 40 layered
model and caches geometry by observed clock positions. It leaves the
already inexpensive single-period equality test unchanged. The original
Stage 40 analyzer and saved results are unchanged.

## Measurement and verification

The declared benchmark takes 32 evenly spaced routes in catalogue order,
both layer orders, and the layered key model: 512 complete convention
outcomes. The reference took 2.428 seconds and the factorized implementation
0.139 seconds, a 17.44-fold speedup on this sample. Timing is a single local
measurement, not a hardware-independent guarantee.

The full optimized scan took 39.006 seconds and reproduced the entire saved
Stage 40 result object: route count, every summary counter, and all 2,407
survivor records with all their fields. The canonical stream of all
1,011,312 optimized outcomes has SHA-256:

```
ac19c6399b3d21cc104f53e865e25dcd9fe4d0a8e12c54dff2aebe4024533d9d
```

Detailed reference equality was checked for every field of the 512 benchmark
outcomes, plus separate planted and real-route unit tests. It was not
checked against the reference for every rejected outcome in the full scan.
The full outcome digest is a reproducibility fingerprint, not independent
proof of correctness. An optional `--compare-reference` mode performs that
stronger, slower comparison if later changes warrant it.

Three factorization tests cover exhaustive binary solution sets and target
predictions, random rectangular systems over 2 and 13 against the existing
solver, exact T A=R identities, dual row combinations, and invalid inputs.
A fourth test compares all fields on fixed real routes and independently
planted layered keys. All four tests pass.

An independent audit exhaustively checked 225 small matrices over fields
2 and 3, 1,561 right-hand sides and 7,465 conditional target sets. It
verified the row transformation, its invertibility, particular solutions,
row-space membership and predicted value sets.

Run:

```
python3 experiments/spiral_periodic_fast.py
python3 -m unittest discover -s experiments -p test_field_factorization.py
python3 -m unittest discover -s experiments -p test_spiral_periodic_fast.py
```

[Timing and verification record](../data/spiral-periodic-performance.json)
· [Factorization](../experiments/field_factorization.py)
· [Optimized runner](../experiments/spiral_periodic_fast.py)

This stage changes execution cost and verification infrastructure. It adds
no new cryptanalytic exclusion or plaintext evidence.
