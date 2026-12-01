# Interrupted keys on the 24 aligned letters

An interrupted key starts again at its first letter after each break. The
breaks can occur anywhere, including inside either crib. On K4, the shortest
compatible key has 22 letters. Ordinary Vigenère requires 23. These bounds
hold for the alphabet conventions below with all break positions free.
The American Cryptogram Association's example uses ORANGE, restarts at
irregular intervals, and uses the whole keyword at least once.
[ACA specification and worked example](https://www.cryptogram.org/downloads/aca.info/ciphers/InterruptedKey.pdf)

## Exact minima

Number the plaintext and ciphertext independently in ordinary or
KRYPTOS-first alphabet order. An aligned letter requires the key rank
*C − P* for Vigenère or *C + P* for Beaufort, modulo 26. Negating every
rank also covers variant Beaufort. Each segment consumes a prefix of the
same freely chosen key. The table gives the shortest possible maximum
segment length across all 97 letters. The column headings 1–4 give the
minimum permitted length of every segment, including both endpoints.

| Plaintext | Ciphertext | Key ranks | 1 | 2 | 3 | 4 | Forced copies of some rank |
|---|---|---|---:|---:|---:|---:|---:|
| A–Z | A–Z | C−P | 23 | 23 | 23 | 23 | ≥3 |
| A–Z | A–Z | C+P | 22 | 22 | 23 | 23 | ≥4 |
| A–Z | KRYPTOS | C−P | 23 | 23 | 23 | 23 | ≥3 |
| A–Z | KRYPTOS | C+P | 23 | 23 | 23 | 23 | ≥4 |
| KRYPTOS | A–Z | C−P | 23 | 23 | 23 | 23 | ≥3 |
| KRYPTOS | A–Z | C+P | 22 | 22 | 23 | 23 | ≥3 |
| KRYPTOS | KRYPTOS | C−P | 23 | 23 | 23 | 23 | ≥3 |
| KRYPTOS | KRYPTOS | C+P | 23 | 23 | 23 | 23 | ≥3 |

With a minimum segment length of one, the longest prefix in an optimal
segmentation gives the exact shortest possible keyword. Any automatic
wrap inside a longer segment can be recorded as another break. A
word-reset system therefore requires both a keyword and at least one
plaintext word of length 22 or more under these conventions.

For a check on attainability, choose ordinary Beaufort and key ranks
written A = 0 as `LJODEGKUKKKOCGGBGOKTRU`. Start segments at positions
1, 21, 23, 34, 53, 75 and 97. Their lengths are 20, 2, 11, 19, 22, 22
and 1. Adding the observed ciphertext and plaintext ranks yields the
assigned key rank at all 24 known positions. This key was fitted to the
cribs. Among 100 controls, 52 attained exactly the same minimum of 22
after searching all eight conventions. The other controls attained 19
(1), 20 (4), or 21 (43). Each control shuffled just the 24 crib-aligned
ciphertext letters, preserving their counts, plaintext and positions.

## What the shortest keys force outside the cribs

At length 22 there are exactly four convention-and-key pairs. Each
forces an uninterrupted stretch of at least nine unpublished letters
under every compatible choice of breaks. The table lists the longest
such stretch for each key. Both conventions use ordinary ciphertext
ranks and the Beaufort sum. The key strings encode ranks with A = 0.

| Plaintext alphabet | Key ranks | Forced positions | Forced plaintext |
| --- | --- | --- | --- |
| A–Z | `KLJLJODEGKUOCGGBGOKTRU` | 53–63 | `AAPIBOHWTFT` |
| A–Z | `KLOCGGBGOKTRUJLJODEGKU` | 9–21 | `EEURFONVGFSQY` |
| A–Z | `LJODEGKUKKKOCGGBGOKTRU` | 53–63 | `BYUAWGOMXFJ` |
| KRYPTOS | `KYVJQMIMVQSXZJVQVBRRYW` | 13–21 | `CSAXBAAEZ` |

Across these four keys the possible letters at positions 1, 21 and 62
are respectively VWX, PYZ and FO. These are conditional predictions at
the shortest key length. To enumerate keys independently of the minimum
search, choose the first rank and mark each internal occurrence in a crib
as a possible restart. Enumerate all subsets of those marks. Place the
initial piece anywhere in the key and the remaining pieces at its start.
Join the two partial keys on their common slots. No placement works at
length 21, even allowing independent starting phases for the two cribs.
At length 22 the joint placements fill every slot of each surviving key.
For each key, forward and backward reachability from the start of K4
gives exactly the phases that occur on complete compatible walks.

Length 23 admits 313 convention-and-key pairs. For each of them, minimize
the number of unseen three-letter sequences along a complete reading.
Count overlapping occurrences and compare against the three Stage 5
training books. At each letter, keep the lowest cost attained at the
current key phase and the last two plaintext letters. All histories
reaching that state have the same legal continuations and future costs.
This searches every break pattern without selecting a shortlist.

| Source of observed trigrams | Lowest unseen count, length 22 | Lowest unseen count, length 23 |
| --- | ---: | ---: |
| Three Stage 5 training books | 7 | 6 |
| All 18 works in the pinned Gutenberg archive | 3 | 2 |

Only 60 of 1,343,117 overlapping 97-letter windows in the three held-out
books contain six or more occurrences unseen in the training books.
Inserting the two actual K4 fragments at their published positions in
every window raises the count to 292 (0.022%). These counts weigh against
ordinary continuous English under the two shortest lengths. The windows
overlap, and place names, abbreviations or intentional separators could
change the comparison on K4.
[Corpus and preprocessing](language-data.md)

## A local bound on repeated letters

Write *z* for the first key rank. For each adjacent pair of observed
ranks (*x*, *y*), either *y = z* after a break or *y* follows *x*
in the key. For each *y ≠ z*, count its distinct observed predecessors.
They require at least that many copies of *y* in the key, since a
single slot has only one predecessor. Likewise, the number of distinct
successors of *x* other than *z* bounds the copies of *x* from
below. For each observed rank and for *z*, take the largest of these
two bounds and one. Summing gives a length bound. Taking the maximum
gives the multiplicity bound in the last column. Minimize each bound
over the 26 possible first ranks.

For ordinary Beaufort, for instance, the crib ranks include adjacent
pairs GG and KK. If the first rank is G, the four distinct predecessors
of K force four copies of K. For any other first rank, the four distinct
predecessors of G force four copies of G. The same counting argument
gives the other seven rows. Across all eight conventions, a key whose
symbols each occur at most twice is impossible, including any single
permutation alphabet or any two such alphabets concatenated. This argument
uses only adjacent crib pairs and also allows an unknown opening phase.

## Word boundaries

If EAST and NORTHEAST begin words at 22 and 26 and both words restart
the key, their fourth letter T occupies phase four. The ciphertext is V
at 25 and R at 29. Any fixed deterministic substitution at that phase
is impossible, for any choice of alphabets. The same observation applies
to EAST followed by NORTH. Reading each word backwards from a reset at
its end also fails. The final T of EAST at 25 encrypts to V and the final
T of NORTHEAST at 34 encrypts to S. Both arguments assume the stated word
divisions and consecutive phases within each word.

BERLIN and CLOCK, taken independently as whole forward words beginning
at 64 and 70, also contradict each of the eight arithmetic conventions.
Their second letters alone require different ranks in every case.
Rondeau previously reported negative results for five explicit divisions
of the two cribs under word resets. The free-break search above requires
no word divisions. [Rondeau, experiment 101](https://alexisrondeau.me/k4/exp/0101-key-restarted-at-every-word/)

## Testing whole books as interrupted keys

A break can occur only before a rank equal to the keyword's first rank.
For each candidate first rank, split the two observed rank streams before
every occurrence of that rank. Every resulting piece must appear
uninterrupted somewhere in the keyword. Even the most favorable choice of
first rank forces a piece of at least six letters in every convention.

For a key taken from a text, compare first differences modulo 26 within
each piece to those of the source. This allows any constant offset in the
key numbering. Reverse reading order, reflected ranks and the two possible
key alphabets are included. The screen even allows different pieces to
come from different books and offsets independently. Zero settings survive
that relaxation, so every contiguous excerpt of every tested source is
excluded as an interrupted key.

The pool contains 8,926,240 normalized letters from the K3 plaintext,
the K3 ciphertext and all 18 texts in the NLTK Gutenberg archive,
including the King James Bible. A planted ORANGE key read backwards
with reflected, rotated KRYPTOS numbering survives this screen.
[Pinned Gutenberg archive](language-data.md)

## Reproduction

Run `python3 experiments/interrupted_key.py`. For a proposed maximum
length, the solver tracks phase zero at letter one. After each letter it
can advance one phase within the key or return to zero if the segment
has reached the requested minimum. Between cribs, it computes the
reachable phases using a bit mask. At observed positions it tries every
reachable phase and enforces one rank per shared key slot. A final
reachability check closes the last segment. Lengths are tried in ascending
order starting at the local degree bound above.

The script checks the published ORANGE example with its fixed key and
compares the solver with direct enumeration of every segmentation on
80 seeded eight-letter examples, each at all four minimum lengths.
The default source pool contains the two K3 texts. To reproduce the
extended pool and the held-out window counts, add `--gutenberg gutenberg.zip`.
Run `python3 -m unittest discover -s experiments -p test_interrupted_key.py`
for the comparisons with explicit key walks and segmentations.
