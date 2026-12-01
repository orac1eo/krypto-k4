# Word reversal and anagrams

The two copies of `EAST` rule out a fixed substitution followed by independently
keeping or reversing each word. The argument allows every possible partition
of the 97 letters, including a single block covering the inscription. With an
arbitrary permutation inside each block, the shortest possible maximum block
length is 11. Every fit at that limit requires either a whole block `TNORTH` or
two whole blocks `TN` and `ORTH`.

Both models preserve block order and length. One freely chosen bijection on
A–Z applies throughout the message and commutes with either route. The
positions of the [known letters](sources.md#known-plaintext) supply all the
constraints. Blocks need not be dictionary words, and the tests make no
assumptions about boundaries at the ends of the disclosed clues.

## Keeping or reversing a word

A word kept in forward order produces the same permutation as a string of
singletons. It therefore suffices to consider all partitions with every block
reversed. Within a zero-based inclusive block `[a,b]`, the ciphertext image
of position `j` lies at `a+b-j`. Starting from the first uncovered crib
letter, enumerate all blocks containing it and reject any inconsistent letter
assignments. A gap between such blocks can always be filled with singletons.

A second count uses just the repeated four-letter window. Enumerate its eight
possible internal cut patterns and both outer block edges. Record the four
ciphertext letters exposed by reversal, the required cuts and the required
joins. A bijection maps the four distinct letters of `EAST` to four distinct
symbols. The first copy at 22–25 permits 3,583 distinct four-symbol strings.
The second copy at 31–34 permits 4,495. They share 2,095 strings. For every
one, all choices of blocks for the first copy demand a cut where the second
demands a join, or vice versa. This leaves zero common images under a single
partition. Independently, `BERLINCLOCK` at 64–74 first admits such a reversal
when one permits a block of 48 letters.

Across both fragments the best possible reversal agrees with **20 of the 24
positions**. There are 2,024 ways to omit three clue positions. Two shortcuts
leave 595 cases for a joint search. Discard deletions that retain both
`EAST` copies. For deletions affecting the second fragment, also test the
remaining first fragment on its own. None of the 595 cases fits both
fragments. Keeping all but positions 23, 24, 67 and 70 gives a witness. Reverse
the inclusive blocks 14–22, 25–26, 27–29, 31–33, 34–39, 44–65, 67–69 and
72–97, keeping all other cells fixed. The plaintext letters `ABCEHIKLNORST`
map respectively to `KEASNTCZVRPGQ`. These four mismatches measure the
distance at the published plaintext positions under this specific mechanism.

## Arbitrary permutations within words

For a trial block-length limit, assign each distinct known plaintext letter
one ciphertext symbol. Assign its occurrences to distinct positions containing
that symbol, in increasing order. Equal letters are interchangeable within a
block, and blocks retain their order. A match from position *i* to position
*j* forces every intervening pair of adjacent cells to stay joined. The union
of forced joins must contain no run as long as the proposed length limit.

These conditions suffice. Cut at every free edge. The assigned positions in a
block occupy distinct ciphertext cells, so any bijection between its remaining
positions completes the permutation. Unused alphabet symbols can likewise be
paired arbitrarily. The search retains only inclusion-minimal sets of joins
for a given letter and symbol, since a superset can only restrict the remaining
assignments.

| Length limit | Boundary condition | All 24 known letters fit |
| ---: | --- | --- |
| 10 | Free | No |
| 11 | Free | Yes |
| 11 | Cuts after 25 and 69 | No |
| 12 | Cuts after 25 and 69 | Yes |

The last two rows place a cut at each of `EAST|NORTHEAST` and `BERLIN|CLOCK`
and leave the outer edges of the clues free. At limit 11, testing both choices
at each of the 96 interior edges gives the following necessary boundaries.
Position numbers count from one and name the cell *before* the edge.

| Boundary in every length-11 fit | After positions |
| --- | --- |
| Cut | 13, 24, 30 |
| Join | 14–23, 25, 27–29, 31–38, 59–65, 67–68, 70, 72–77 |

Positions 14–24 must form one block ending in `EAS`. The next six letters at
25–30 are `TNORTH`, with the only optional interior cut after `TN`.

A separate Glucose 4 check reproduced the four table entries and every forced
edge. It represented a partition as a path from 0 to 97 with each step an
entire block. A substitution mapping P to C permits a block precisely when
it contains at least as many ciphertext Cs as known plaintext Ps. With a
shared injective substitution this count condition suffices for all letters
together. The same interval representation, imposing the reflected cell
equations instead of counts, gives a second check on the 20-letter reversal
bound.

If a disclosed word must occupy exactly one block, its letter multiplicities
already decide several cases even when every block has its own substitution.
`NORTHEAST` doubles only T, while `QQPRNGKSS` doubles Q and S. `BERLIN` has
six distinct letters, while `NYPVTT` repeats T. `CLOCK` repeats C, while
`MZFPK` has five distinct letters. Each is an independent contradiction under
the stated boundary assumption.

## Controls and reproduction

Of 39 fixed-seed shuffles of the 97 ciphertext letters, 14 fit the two
`EAST` copies under block reversal. The shuffles measure exact agreement
on those eight positions. With arbitrary block permutations, 11
shuffles fit all 24 clue letters at limit 10 and 21 at limit 11. A minimum
span near 11 carries little discriminatory weight in this control. The exact
cuts and joins describe what a proposed K4 mechanism must do at that span.

The unit test enumerates every allowed partition and cell permutation of five
positions and compares both solvers on every five-letter string over a
three-symbol ciphertext alphabet, at four length limits. It also tests a
planted block reversal and an incompatible forced cut. The experiment prints
a positional witness for the general anagram fit and verifies it with a
separate explicit partition check.

```sh
python3 experiments/word_routes.py --shuffles 39
python3 experiments/word_routes.py --reversal-distance
python3 -m unittest discover -s experiments -p test_word_routes.py
```
