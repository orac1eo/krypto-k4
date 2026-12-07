# A spiral followed by an unknown column key

## Prespecified Stage47 scope

Freeze the PK9 top-right downward clockwise width-12 spiral, with the
Stage40 ragged-cell rule for 97 letters. Follow it by a row-filled,
downward-read eight-column transposition, enumerating all 8! column orders.
The first numerical key has period 9, the length of CLEPSYDRA. The second
key has period 1 (primary PK9 structure) or 4, 5, 6, 7 (separate two-sided
extensions). Plaintext and ciphertext independently use A–Z or KRYPTOS,
with both signs. No unknown intermediate alphabet is introduced.

This is 1,612,800 labelled settings. A constant second key is absorbed into
the first key, so the period-1 arm includes the original one-sided recipe.
The other arms are additional hypotheses. All column orders are allowed;
no vocabulary filter is applied. Column reversals, other widths and spiral
orientations are outside this experiment. The public PK9 recipe supplies
the mechanism and lengths, not evidence that Sanborn used this mechanism.

Stream orders lexicographically. Run a fixed first-128-order pilot, then
all orders without selecting scope from the pilot outcome. Use exact
modulo-26 phase graphs, first fitting EASTNORTHEAST and then testing
BERLINCLOCK jointly. Preserve an outcome digest, rank histogram and
contradiction examples. Enumerate every full shift stream for survivors
with at most two remaining image dimensions; report larger spaces without
claiming recovery. Verify every reported reading by re-encryption.

Source and existing exclusions: [public PK9](ctf-late-solutions.md),
[one-layer unknown columns](column-orders.md),
[two-sided spiral graphs](spiral-phase-graph.md).

## Coordinate model and controls

Write `S` for the spiral's output-to-source permutation and `T` for the
column route. Their composition is `R[j] = S[T[j]]`. At ciphertext output
`j`, the key phases are `R[j] mod 9` and `j mod q`. These differ from
advancing both keys through the same text. The graph has 9+q vertices and
at most 8+q independent shift coordinates, so the largest arm has at
least nine cycle constraints among its 24 observations.

A literal positive-control encoder shifts the plaintext, walks the
spiral with an independent turning walker, fills a new eight-column grid
row by row, reads columns and applies the final key. Ragged 97-letter
plants cover every arm and all eight conventions, including exact
re-encryption of every enumerated completion. To enumerate completions,
fix one crib-component offset inside each full-graph component; the
remaining offsets parameterize distinct full-length shifts exactly.

A separate control uses the actual 144-letter PK9 ciphertext and only
reference letters at positions 22–34 and 64–74. It discloses the source
spiral, alphabet and first period, but withholds the column order and all
numerical key values. Across all 40,320 orders, exactly one fits these
24 letters. Its recovered reading agrees with all 144 reference letters.
The independent encoder also reproduces the source ciphertext using
CLEPSYDRA and BEAMWORK. This is genuine conditional recovery of the
withheld order, although the mechanism and periods are supplied.

The two focused tests pass in 29.73 seconds. The fixed first-128-order
pilot took 0.282 seconds; its five arms had no joint fits. The full scan
uses the frozen scope regardless of that result.

## K4 results

| Second period | Settings | First-fragment fits | Marginal rejections | Joint-only rejections | Joint fits |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1: primary PK9 structure | 322,560 | 0 | 0 | 0 | 0 |
| 4 | 322,560 | 9,472 | 9,472 | 0 | 0 |
| 5 | 322,560 | 51,752 | 51,752 | 0 | 0 |
| 6 | 322,560 | 27,632 | 27,632 | 0 | 0 |
| 7 | 322,560 | 124,592 | 124,231 | 361 | 0 |

All 1,612,800 settings are excluded. The primary source-derived arm fails
on EASTNORTHEAST alone. The extensions admit 213,448 first-fragment fits,
all rejected by BERLINCLOCK. Among the 361 joint-only rejections, 97 do
predict some second-fragment letters correctly and 264 predict none;
shared unknown component offsets still impose inconsistent joint cycles.
There are no surviving complete shift streams to enumerate for K4.

The complete streamed run took 140.62 seconds with concurrent validation.
The 128-order timing was a pilot extrapolation, not a promised runtime;
constraint outcomes and concurrent CPU load change the cost. The results
exclude this fixed composition and its declared key spaces, not arbitrary
compositions of columnar transpositions and substitutions.

```
python3 experiments/keyed_spiral_periodic.py --limit 128
python3 experiments/keyed_spiral_periodic.py --save-results data/keyed-spiral-periodic.json
python3 -m unittest discover -s experiments -p test_keyed_spiral_periodic.py
```

[data/keyed-spiral-periodic.json](../data/keyed-spiral-periodic.json) records
per-arm counts, the rank histogram, contradiction examples and all
survivors (an empty list). Its outcome SHA256 is
`a65867328819910b972e077694fb3beef94ac23a29da47e7f2dad498b7f3db60`.
The hash covers all 201,600 route/period cases, in lexicographic order of
column permutation and second-period order 1,4,5,6,7. Each compact JSON
record `[order, second_period, case]` includes the full eight-convention
case output, followed by a newline. Runtime is outside the digest.

An independent review compared all 40,320 composed ragged routes with a
literal grid construction, reproduced the complete PK9 source ciphertext,
and checked the completion enumeration against all 26^4 raw key
assignments on connected and disconnected small graphs. The distinct
reading sets agree exactly, including removal of redundant key gauges.
