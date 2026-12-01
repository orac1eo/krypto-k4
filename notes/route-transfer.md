# Moving the K3 worksheets to a 97-letter message

The K3 reference plaintext fills a rectangle of 8 rows by 42 columns.
The intermediate sequence fills a second rectangle of 24 rows by 14 columns. At each step fill left to right, then
read each column from its foot upwards, taking columns from left to right.
The result agrees with all 336 K3 ciphertext letters. The final Q in the
plaintext participates in the transposition. The question mark following
the K3 ciphertext on the copper sits outside the two rectangles.
[Worksheet evidence](k3-sources.md) · [Reference texts](../data/k3.json)

K4 has prime length. It cannot fill a rectangle with both dimensions greater
than one without adding or removing cells. There are at least two distinct
things one could preserve from K3: the physical column-reading instructions,
or the arithmetic permutation those instructions produce. We tested both.

## Preserve the worksheet widths

Keep widths 42 and 14. At the end of each pass, skip unoccupied cells and
pack the result left to right for the next pass. Also try 14 then 42 as a
sensitivity check. We used no padding letters, interior holes, free offsets
or row-dependent keys. Each route is paired with the eight shift tests from
[Stage 1](periods.md), all periods 1–97, and both orders of encryption.
For a shift before the route, the key advances in plaintext order. For a
shift after the route, the key advances in ciphertext order.

A phase containing *k* known letters fixes one shift and imposes *k* − 1
equality checks. The sum over phases is 24 minus the number of occupied
phases. It measures how many constraints a fit with the cribs has actually
passed. Two configurations can pass exactly the same check.

| Widths | Shift applied | Contradicted | Passed one or more checks | No checks |
| --- | --- | ---: | ---: | ---: |
| 42 then 14 | Before the route | 392 | 0 | 384 |
| 42 then 14 | After the route | 499 | 5 | 272 |
| 14 then 42 | Before the route | 392 | 0 | 384 |
| 14 then 42 | After the route | 630 | 2 | 144 |

Every period through 26 is contradicted. The seven checked fits each pass
one equality; together they involve four distinct pairs of observations.
For example, with widths 42 then 14 and a Beaufort shift after the route,
periods 46 and 92 can both compare ciphertext positions 2 and 94. Both
are relying on the same pair, 92 places apart.

Of the 3,104 configurations, 208 have exactly one equality to test.
A random permutation of the ciphertext preserves letter frequencies. In
this control the two tested letters are an ordered sample from 97 × 96
position pairs. Counting the successful draws for each configuration
and summing their probabilities gives **74,676 / 9,312 = 8.0193** expected
single-check fits. The observed count is seven. This expectation needs no
independence assumption across configurations.

### How much would a copying discrepancy change the result?

The [K1 worksheet](k1-check.md) has a local key deviation at position 57.
To measure sensitivity to such deviations, let the key change independently
at individual observed positions. For each phase choose the most frequent
required shift. The exact minimum number of exceptions is 24 minus the
sum of those largest frequencies. Neither insertion nor skipped key advances
is modeled by this operation.

After minimizing over both worksheet orders, both layer orders and all
eight shift tests, periods 8 and 10 each require at least **11 of 24**
observed shifts to depart from the repeating key. Among periods 1–13 the
minimum is nine. Period 26 is the first that needs only one local change.
A single slip of the kind observable in K1 cannot rescue a short key of
either historical keyword length in these two routes.

## Preserve the modular permutation

In a full rectangle of height *h* and width *w*, let *r*, *c* be zero-based
row and column. The one-based input position is *i* = *wr* + *c* + 1.
Reading upward puts the letter at *j* = *h*(*c* + 1) − *r*. Therefore
*j* ≡ *hi* (mod *hw* + 1). Two complete turns multiply their heights:
for K3, *j* ≡ 192*i* (mod 337). The inverse reads from input position
251*j* (mod 337). This verifies all 336 position mappings and explains why
switching the two widths leaves K3's final ciphertext unchanged. The two
orders agree at just one position on the ragged K4 grids.
[Bean's K3 derivation, slide 18](https://richardbean.id.au/presentations/2019-04-02%20kryptos-math3302.pdf#page=18)

Keeping the forward multiplier 192 and replacing 337 with 98 fails before
any letters are considered: input positions 1 and 50 both map to 94. As an
alternative hypothesis we tested every invertible multiplier modulo 98.
For each ciphertext position *j* = 1,…,97, read plaintext position
*mj* mod 98, with no additive offset. Exactly 42 multipliers give
permutations. All fix position 49. The unoccupied residue 0 supplies the
arithmetic boundary; no letter or question mark is added to the text.

Across 42 routes, two layer orders, eight shift tests and 97 periods,
39,333 configurations contradict the cribs, 25,696 make no comparison
and 155 pass at least one check. The smallest period with a checked fit
is 23. The **largest number of checks in a consistent fit is two**.

To calibrate this maximum, we held the cribs in place, shuffled the 97
ciphertext letters, and repeated the entire search for each shuffle. With
199 shuffles and seed 20261202, the distribution of maxima was:

| Maximum checks in a consistent fit | 1 | 2 | 3 | 4 |
| --- | ---: | ---: | ---: | ---: |
| Shuffled ciphertexts | 3 | 166 | 29 | 1 |

196 of 199 shuffled texts reached or exceeded K4's result. This comparison
accounts for taking the best fit over the whole specified search. It
provides no evidence for promoting an individual multiplier on crib fit
alone. The conclusion applies to exact cribs and these specified routes and
shift rules. It leaves other physical layouts and key schedules open.

Rondeau has also tested ragged double turns and affine routes with free
offsets modulo 97. His modular family uses a different modulus from the
anchored modulo-98 family here. [Experiment 0008](https://alexisrondeau.me/k4/exp/0008-k3-formula-all-shifts-then-tableau/)


## Allow every possible single substitution alphabet

A fixed letter substitution commutes with a permutation of positions. This
lets us cover both layer orders at once, without assuming either alphabet
or a shift formula. There is a short obstruction for the 42 anchored modular
routes and the two ragged routes. Plaintext positions 26 and 69 both contain
N. On **every one of the 44 routes**, their destination letters differ.
For example, the 42-then-14 route sends them to positions 59 and 66, where
the copper has W and P. A single deterministic letter map cannot do this.

To assess tolerance to exceptions, form a table of counts for each
plaintext/ciphertext pair after fixing a route. A bijective substitution
selects at most one cell per row and per column. Maximizing the sum of
selected counts finds the greatest number of the 24 observations a single
alphabet can satisfy. Any partial one-to-one assignment can be completed
on the unused letters. [Exact search](../experiments/substitution_routes.py)

| Position routes searched | Count | Best matches out of 24 | Minimum local exceptions |
| --- | ---: | ---: | ---: |
| Two worksheet routes and all anchored multipliers modulo 98 | 44 | 15 | 9 |
| All cyclic starts and strides on the 97 letters | 9,312 | 17 | 7 |

The second family maps zero-based plaintext index *i* to ciphertext index
(*offset* + *stride* × *i*) mod 97. All 97 offsets and 96 nonzero strides
are admissible. Only (offset 59, stride 19) and (offset 23, stride 75)
attain 17 matches. This explicitly tests the freedom to choose a different
starting cell. Even six isolated letter exceptions are insufficient.
These bounds concern a single substitution alphabet. A changing alphabet
or a route with a nonconstant stride is a different hypothesis.
