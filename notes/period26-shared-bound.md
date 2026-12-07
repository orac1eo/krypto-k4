# A shared-variable bound for period-26 completion

Stage 58 improves the weak pruning observed in the
[100,000-pair prefix pilot](period26-bound-pilot.md). It benchmarks a fixed,
diversified set of 1,072 pair labels. It does not run the complete
265,330,418-pair search.

## Fixed sample and incumbent

Let N = 265,330,418. Select the ordinals floor(i(N−1)/1023) for i = 0,…,1023,
then add the first and last ordinal of each of the 25 matching groups and
deduplicate. This produces 1,072 labels. A cumulative group-size array,
binary search, and quotient/remainder locate each pair directly; the
implementation never expands the intervening Cartesian products.

The alphabet catalogue, memberships, numerical period-26 key model and
fourgram objective are unchanged. Exact completion of every sampled parent
uses the independently implemented Stage 55 engine, with independent Python
re-encryption and rescoring. The sample covers 18,841,472 complete key
labels. It is systematic, not a random sample or an exclusion certificate.

The best sample score is −240842, at ordinal 82,996,806, weaker than the
already verified Stage 57 incumbent of −238603 at ordinal 26,221. Both
bounds are therefore compared against the same stronger Stage 57 incumbent,
which is re-encrypted and rescored again before use. The artifact also
retains the comparison under the sample-derived incumbent; the sample
membership does not depend on either result.

For a parent at ordinal j with upper bound U, pruning is safe if U < S, or
if U = S and j is no earlier than the incumbent ordinal. The latter condition
preserves the preferred answer under score, global pair ordinal, and numeric
assignment tie order. A later seed cannot discard an earlier tied parent.

## Relaxation

Write the three free numerical key values as x, y and z. Fixed letters
supply a constant factor. Windows involving one variable produce unary
factors; windows involving two variables produce adjacent-pair factors.
Those factors remain exact and are summed across all their occurrences.

A window containing all three variables is replaced by its maximum over
the middle variable y, holding x and z fixed. The existing radix-27 wildcard
table supplies this value with one lookup. The replacement is a pair factor
on (x,z). The relaxed middle-variable choice may differ between triple
windows and from the y used by the other factors.

The resulting upper bound is

```
max_{x,y,z} [constant + U0(x) + U1(y) + U2(z)
            + F01(x,y) + F12(y,z) + G02(x,z)],
```

where G02 sums the separately relaxed triple-window factors. Maximization
over all 26^3 assignments is implemented as 676 endpoint combinations,
each maximizing over 26 middle values. Every real key remains feasible in
the relaxation. Conversely, the relaxation still shares endpoint values
across windows. Thus, for every tested parent,

```
exact optimum <= shared-variable bound <= independent-window bound.
```

The implementation checks both inequalities for every sampled parent.
Constructing the new factors uses 11,076 wildcard-table lookups per parent,
compared with 146,276 fourgram lookups for exact factors. The triangle
maximization adds 17,576 inexpensive factor-sum evaluations per parent.

## Results

With the common verified incumbent −238603:

| Measurement | Independent windows | Shared variables |
|---|---:|---:|
| Sampled labels | 1,072 | 1,072 |
| Labels pruned | 2 | 1,045 |
| Pruning fraction | 0.187% | 97.481% |
| Labels requiring exact completion | 1,070 | 27 |
| Measured bound-kernel time | 0.001832 s | 0.161903 s |

With only the weaker sample-derived incumbent, the respective pruning
counts are 1 and 1,018. Using the same incumbent on both sides isolates the
improvement due to the bound.

The exact batch took 2.634048 seconds. The new bound averaged about 151
microseconds per parent. Its process took 0.280200 seconds including input
parsing, output and a 0.021363-second wildcard-table precomputation. Complete
Python preparation, exact optimization, bound comparison and independent
verification took 6.277701 seconds. Timings are measurements of this run,
not stable hardware guarantees.

A simple same-rate scenario applies the measured per-parent bound cost and
sample survivor fraction to all 265,330,418 labels, charging each survivor
the exact batch's mean cost. It gives 651,190 seconds for the old bound and
56,493 seconds, or 15.69 hours, for the shared-variable bound on one core.
This model excludes full-scan decoding and dispatch overhead, combines a
bound-kernel time with a batch exact-completion time, and assumes the sample
survivor fraction transfers to all labels. It is an engineering scenario,
not a calibrated forecast.

The host reports eight logical CPUs without a configured CPU quota. An
ideal eight-way division of the new scenario would be 1.96 hours, before
coordination, memory effects, uneven survivors and host contention. No
parallel throughput or full-family runtime has been measured. A production
scan would need native parent preparation, deterministic global ordinals,
validated seed sharing, atomic progress checkpoints and a reviewed budget.
No full scan was launched in this stage.

## Verification and scope

Three focused tests check direct ordinal lookup against literal Cartesian
expansion, preserve earlier ties against a later incumbent, and compare
six seeded literal-cipher controls with the exact engine. A constant positive
weight table checks that the bound does not rely on negative weights. The
controls test mechanics and inequalities rather than language recovery.

Every sampled parent optimum, both bounds, pair identity, assignment, key
and reading is retained. The artifact records sample-order, census, model,
native-source, exact-engine and prior-incumbent artifact hashes. No sampled
reading establishes a K4 solution, and unvisited labels remain unresolved.

```
python3 experiments/period26_shared_bound.py --save-results data/period26-shared-bound.json
python3 -m unittest discover -s experiments -p test_period26_shared_bound.py
```

[Bound engine](../experiments/period26_shared_bound.cpp) ·
[Sample preparation and verification](../experiments/period26_shared_bound.py) ·
[Tests](../experiments/test_period26_shared_bound.py) ·
[All sampled results](../data/period26-shared-bound.json)
