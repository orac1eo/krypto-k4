# Mixed-alphabet layers across the spiral catalogue

## Prespecified scope

Extend the unchanged Stage 45 numerical construction to every one of the
2,341 distinct ragged spiral permutations in Stage 40. Periods p and q
independently range over 4,5,6,7. Retain the two ordinary/KRYPTOS intermediate
rank conversions and all eight outer alphabet/sign conventions. This gives
599,296 labelled settings. No new alphabet, key vocabulary or outcome-based
route selection is introduced.

The exact permutation-constraint solver from Stage 45 checks every
connected component at all 26 root values. Isolated U slots are included,
and unobserved V slots contribute explicit factors of 26 to the total
number of complete keys. No additive gauge is imposed. Complete setting
records are hashed in a fixed order; aggregates retain graph counts and
all nonzero solution counts. Every survivor retains its factorized complete
key space and one fully re-encrypted witness, rather than pretending that
one arbitrary completion is unique. Nothing is truncated during solving.

A fixed pilot comprises the first 32 routes in catalogue order. Its timing
will estimate full runtime before the remaining scan. It is included in
the final complete scan, not used to select variants or stop rules.

## Results

All 599,296 settings fail the complete clue system. The solver examined
23,504,000 component-root values. It did not enumerate products between
independent components: any component with zero assignments already proves
that the complete key space is empty.

| Number of U-slot components | Settings |
| --- | ---: |
| 1 | 460,656 |
| 2 | 64,288 |
| 3 | 27,392 |
| 4 | 24,336 |
| 5 | 7,920 |
| 6 | 7,280 |
| 7 | 7,424 |

The 32-route pilot took 2.285 seconds and predicted about 167 seconds for
the full scope. The complete run took 143.602 seconds. These are local
measurements under concurrent workload, not hardware-independent bounds.
The canonical complete-case stream has SHA-256

```
81a7c4ed80dac6618c84e0a4c72578b206b6779cd09b7774bc73adb550259aad
```

The saved record contains the complete graph-component and component-solution
histograms, the empty survivor list and the pilot digest. The digest is a
reproducibility check, not an independent correctness proof. The unchanged
Stage 45 solver has exhaustive small-domain controls and independent
opposite-variable elimination checks. A new driver-level positive control
independently constructs physical intermediate letters, walks the width-12
spiral and applies the second key; its true period, conversion and outer
convention remain in the retained complete solution space.

An independent audit eliminated U instead of V on 32 evenly spaced routes
at indices floor(i*2340/31), i=0,...,31. All 8,192 sampled settings agreed
on full and first-fragment key counts. None fit both fragments; 687 fit
the first fragment. This sample includes 6,352 connected and 1,840
multi-component U graphs, covering component counts from one through seven.
It is a sampled independent audit, not a second full-catalogue execution.

The exclusion covers this explicit spiral catalogue and the short periods
4–7 under the two fixed intermediate conversions. It leaves arbitrary
intermediate permutations, longer periods, other route conventions and
additional layers open. No new plaintext letter follows from the result.

Run `python3 experiments/mixed_spiral_layers.py --save-results data/mixed-spiral-layers.json`.
[Complete driver](../experiments/mixed_spiral_layers.py)
· [Aggregate results and digest](../data/mixed-spiral-layers.json)
· [Independent positive control](../experiments/test_mixed_spiral_layers.py)
· [Exact constraint solver](mixed-alphabet-layers.md)
