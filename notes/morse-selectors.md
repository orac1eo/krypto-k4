# Selecting a substitution table with a Morse signal

Suppose a source transmits Morse while K4 advances one letter per dot-time
unit. Use one fixed substitution during a dot, another during a dash and
a third during silence. Each table can be any permutation of A–Z. A binary
on/off signal selecting only two tables already fails: the three known
occurrences of E encrypt to F, G and Y. Three tables are the smallest
number worth testing.

## On the entrance strips

Mark timing follows one unit per dot, three per dash, one silent unit within
a character and three between characters. These are signal durations
assigned to the photographed groups. The fixture does not measure copper
in dot-time units. Read each finite strip in both directions, including
offsets inside a mark or space. [Transcription and its limits](morse-sources.md) ·
[ITU Morse specification](https://www.itu.int/rec/R-REC-M.1677-1-200910-I/)

With three-unit group gaps there are 258 labelled placements covering the
two public fragments at their engraved separation. One fits the first
fragment: start its first letter at zero-based offset 9 in the reverse
MEMORY strip. Freeze the tables there. Of eleven letters in the second
fragment, the training data predict H at 64, T at 67, E at 72, R at 73
and A at 74. The public values are B, L, O, C and K. This is a direct
failed prediction. Among 999 independently shuffled collections of the
same Morse groups, 23 have at least one two-fragment fit. Source groups
are shuffled only within their original row.

Allowing every group gap to be either three or seven units produces
302,916 placements covering both cribs, including 19,040 that cover the
full message. Of the former, 3,028 fit the first fragment and none fits
both. As a separate edge check, join the two photographed portions of the
VIRTUALLY row across their seam. Join those of INVISIBLE by restoring
the split three-dot S. With ordinary letter gaps these traces are 101 and
95 units long. The first has ten directed full-message placements and
none fits both cribs. Restoring either seam is an additional assumption.

## What any A–Z Morse text would have to transmit

Drop the proposed source and allow any sequence of Morse letters, including
three- or seven-unit gaps between consecutive letters. An observation
places a plaintext/ciphertext pair into the table selected at its position.
Two observations must occupy different tables when they agree on precisely
one side. These pairwise constraints suffice since every partial injection
on a finite alphabet extends to a permutation.

An automaton represents the signal by the unconsumed suffix of a timed
letter and its following gap. Once the gap ends, any new letter may start.
K4 can begin and end anywhere in the transmission. Enumerate the signals
over the 13 and 11 known letters and connect them across the 29 unobserved
units. In forward Morse, nine signals fit the first fragment on its own,
47 fit the second, and exactly two pairs fit both. Reversing the source
admits the same two pairs. Here `.` is a dot unit, `-` is one unit of
a three-unit dash and `_` is silence.

| 22–34 | 64–74 |
| --- | --- |
| `._---_.___._.` | `---_._---_-` |
| `._---_.___._.` | `---_._---__` |

Every dot onset now lies at an even K4 position. For instance, position
39 carries ciphertext Q and must be dash or silence. In the dash table
Q decrypts to N and in the silence table to O. Taking the union over all
legal completions of the signal and the permutations gives three exact
two-letter domains outside the cribs: 39 is N/O, 61 is B/H, and 97 is S/T.
Each of their eight joint combinations is feasible. A separate SAT check
tiled the 97 positions with timed Morse letters and queried each possible
letter at all three sites. These restrictions require the three-table
model and a signal made from A–Z. The observed copper strips supply no
such joint fit under the tested timing conventions.

## Trying the preceding passage as the signal source

The PK5 recovery control motivated an exploratory transfer. Transmit the
336 letters of K3 as Morse using three-unit interletter gaps. Try its
plaintext, intermediate worksheet and ciphertext. Each produces 3,011
units and 5,830 complete directed windows. The plaintext gives one fit,
at offset 2,143 from the beginning of the reversed signal. The intermediate
and final ciphertext give none. On the forward source the window runs
backwards through letters 92–82, within `RWAYWASREMO`. Fitting on the
first K4 fragment alone gives 109 plaintext-source placements and the one
eventual joint fit directly predicts zero letters in the second fragment.
[PK5 control](pk5-running-key.md) · [K3 worksheets](k3-sources.md)

For a matched source control, uniformly shuffle the 336 K3 letters and
apply both historical worksheet permutations to the same draw. Scan the
same offsets on all three resulting texts. Of 999 draws, 180 have a fit
in the untransposed source and 466 have a fit in at least one of the
three layouts. A second control takes consecutive nonoverlapping blocks
of 336 letters from the three Stage 5 held-out books, discarding the
short final block in each book.

| Source | Blocks | Hit in original order | Hit in any of the three layouts |
| --- | ---: | ---: | ---: |
| Carroll | 320 | 32 | 123 |
| Edgeworth | 2,063 | 245 | 788 |
| Whitman | 1,613 | 159 | 576 |

All 1,487 matching blocks satisfy exactly the same K4 crib equations.
K3 has independent standing as the preceding passage, but finding one
compatible placement in it supplies little discrimination. The evaluation
of its full reading uses the 18 additional letters determined by the
tables and schedule. [Recovery experiment](morse-k3-recovery.md)

Run `python3 experiments/morse_selectors.py --shuffles 999`. Add
`--corpus gutenberg.zip` for the literary source controls.
[Solver](../experiments/morse_selectors.py) ·
[Enumeration checks](../experiments/test_morse_selectors.py) ·
[Corpus](language-data.md)
