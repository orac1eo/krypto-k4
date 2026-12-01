# Free column order and reading direction

The K3 worksheets use two passes over rectangular grids. Each reads whole
columns from the bottom upwards. On K4 we tested one ragged grid with an
unknown column order and an independent up/down choice for each column.
This includes uniformly upward, uniformly downward and alternating readings.
We tried both the resulting permutation and its inverse. The historical
worksheet supplies the column-reading operation and width 14. The free order,
variable directions and other widths are extensions. Other public experiments
also cover keyed column orders with periodic substitutions under their own
direction conventions. [K3 worksheets](k3-sources.md) ·
[Prior columnar experiments](https://github.com/nitsuah/kryptos/blob/main/docs/analysis/K4_NEGATIVE_SPACE.md)

## Exact search

Put the 97 letters into rows from left to right. For width `w`, write
`97 = h*w + r`. The first `r` physical columns have length `h+1` and the
rest have length `h`. If a column follows `a` long columns and `b` short
columns, its output offset is `a*(h+1) + b*h`. Enumerate these offsets
and the two directions for each physical column. A complete route chooses
one placement per physical column and covers each output position exactly
once. With the inverse route, the known plaintext occupies the output
positions of the same grid operation.

For a single arbitrary substitution alphabet, a placement implies several
plaintext/ciphertext pairs. The algorithm discards internally inconsistent
placements and precomputes conflicts between pairs of placements. Two
placements conflict if they use the same physical column, overlap in the
output, or violate injectivity or consistency of the alphabet. Every
surviving partial bijection extends to a full alphabet.

The search uses an integer bit set for the still viable placements and
branches on the remaining column or start of an uncovered interval with
the fewest options. It rejects a gap whose length cannot be tiled by the
available grid sizes. The periodic experiment uses the same placements.
A placement instead fixes a shift at each touched key phase. Different
phases can have the same shift. These rules count complete labelled
routes exactly. Distinct routes may imply the same crib constraints.
[Solver](../experiments/column_order.py) ·
[Independent brute-force checks](../experiments/test_column_order.py)

| Monoalphabetic width | Direct routes fitting all 24 letters | Inverse routes fitting all 24 letters |
| --- | ---: | ---: |
| 2–17 | 0 | 0 |
| 18 | 5,336 | 0 |
| 19 | 479,232 | 0 |

Widths 2–17 cover 96,072,379,591,439,563,120 labelled choices when both
permutation senses are counted. One arbitrary letter substitution commutes
with every route. At a fixed fitting route the cribs name 13 distinct
plaintext letters. All 26 ciphertext letters occur. Exactly 13! distinct
complete readings survive at each such route.

At width 18 we checked all 5,336 direct routes. A mapped ciphertext symbol
determines a plaintext letter. An unmapped symbol can receive any unused
plaintext label. Taking the union over all fitting routes gives these exact
marginal domains.

| Number of permitted plaintext letters | 22 | 23 | 24 | 25 | 26 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Unknown positions | 3 | 6 | 15 | 22 | 27 |

The three smallest domains occur at positions 35, 47 and 58.

Across the 24 published plaintext letters, the parity of the one-based
position plus the A–Z index of the ciphertext at that same position is
constant within each plaintext-letter class. Test the hypothesis that
this extends to all 97 positions. Once a route is fixed, identical symbols
in the restored ciphertext have identical plaintext labels under every
monoalphabetic key. In each of these 26 classes count odd and even bits
and add the smaller counts. This gives the minimum number of parity
exceptions over every choice of a bit for each class. Across the 5,336
routes the minimum is **14**, attained by two routes. Requiring the 13
named classes to retain their crib parity gives the same minimum. All
14 exceptions in that comparison fall outside the known plaintext.
This rules out the conjunction of the width-18 model and exact global
parity. [Patrick's observation and conventions](https://www.kryptosbot.com/crib-parity)

We also used KRYPTOS order on both sides of Vigenère addition and let every
key shift vary freely at periods 8 and 10, the lengths of the K2 and K1
keywords. The key advances in plaintext order when applied before the route,
or in ciphertext order when applied afterwards. All widths 2–14, both
route senses and both shift timings give zero compatible routes for either
period. This exclusion tests arbitrary keys of the stated lengths.

## Controls

Each monoalphabetic planted ciphertext preserves both the 97-letter K4
ciphertext inventory and the exact 24 known plaintext letters. Assign
distinct ciphertext symbols to the crib letters in decreasing order of
required multiplicity. Shuffle the remaining symbols into the hidden
positions and apply a random route and direction set. Two trials per
condition use seed 20261206. The counts illustrate how strongly the unknown
parts of the route can be underdetermined even on a true positive.

| Width | Direct positive route counts | Inverse positive route counts |
| --- | --- | --- |
| 7 | 1, 1 | 16, 48 |
| 10 | 1, 1 | 18,432, 12,288 |
| 14 | 2, 2 | 1,486,356,480 in both |

Separately, none of 99 shuffled K4 ciphertexts with seed 20261207 has a
fitting width-14 route in either direction. The periodic control uses
seed 20261208, random keys and width 14, with each period, route sense and
shift timing. The small-grid tests compare exact counts with explicit
enumeration of orders and directions. All eight periodic controls fit.
The four direct examples pass with two routes each. The four inverse
examples each admit 1,114,767,360 routes.

## A necessary plaintext property

A fixed bijection and a transposition preserve the sorted letter inventory
of a text. K4 contains every letter A–Z, with maximum frequency eight.
A plaintext in this model must itself be a pangram with exactly that
inventory. This applies to every possible position permutation.

For scale, take every 97-letter window in the six books from the
[pinned corpus](language-data.md), using the same normalization and
never crossing a book boundary. None of the 3,290,596 overlapping original
windows is a pangram. Replacing positions 22–34 and 64–74 with the actual
K4 crib strings produces three pangrams at consecutive zero-based offsets
775693–775695 in Moby-Dick. Each contains a letter more than eight times.
The counts describe this corpus. An artist can deliberately choose or
construct a pangram.

## Reproduce

Run these commands from the repository root. The default command tests both
monoalphabetic route senses at widths 2–17. Each period command tests widths
2–14. The domain command enumerates complete direct routes and all permitted
letters there.

```sh
python3 experiments/column_order.py
python3 experiments/column_order.py --width 18
python3 experiments/column_order.py --width 19
python3 experiments/column_order.py --width 18 --domains
python3 experiments/column_order.py --period 8
python3 experiments/column_order.py --period 10
python3 experiments/column_order.py --controls
python3 -m unittest discover -s experiments -p test_column_order.py
```

On a Core i7-10510U using CPython 3.12.3, the width-19 count in both
directions took 9.06 seconds. The width-18 direct domain and parity
enumeration took 63.55 seconds and reached 74,972 KiB peak resident
memory. Timings include solver setup and vary with concurrent load.

The optional corpus check takes the same local `gutenberg.zip` used to
regenerate the [language fixtures](language-data.md).

```sh
PYTHONPATH=experiments python3 - <<'PY'
from collections import Counter
from zipfile import ZipFile
from english_model import HELD_OUT, TRAIN, archive_letters

total = natural = with_cribs = 0
with ZipFile("gutenberg.zip") as archive:
    for work in TRAIN + HELD_OUT:
        letters = archive_letters(archive, work)
        for i in range(len(letters) - 96):
            window = letters[i:i + 97]
            total += 1
            natural += len(set(window)) == 26
            sample = window[:21] + b"EASTNORTHEAST" + window[34:63] + b"BERLINCLOCK" + window[74:]
            if len(set(sample)) == 26:
                with_cribs += 1
                print(work, i, max(Counter(sample).values()))
print(total, natural, with_cribs)
PY
```
