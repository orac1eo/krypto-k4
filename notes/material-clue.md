# What one omitted worksheet cell changes

In April 2006 Sanborn told the Kryptos Group that a character was missing
near the end of K2. The group recovered the omitted ciphertext S and
Sanborn confirmed the resulting plaintext. In the final cells, the
engraved `EWJLLAETG` decrypts to `TIDBYROWS` under the KRYPTOS alphabet
and ABSCISSA key. Inserting S immediately after E gives `ESWJLLAETG`
and `TXLAYERTWO`. The later eight letters on the copper are identical in
both readings. Their key phases differ by one.
[Dunin's account of the correction](https://www.elonka.com/kryptos/CorrectedK2Announcement.html)
· [NSA reconstruction, figures 32–34](https://www.nsa.gov/portals/75/documents/news-features/declassified-documents/cia-kryptos-sculpture/KRYPTOS_Summary.pdf#page=24)

We tested this operation on K4. A worksheet cell can be omitted when
transferring the text to the copper. The repeating key advances over
that cell, leaving every later engraved letter one phase ahead. Each of
the 24 public plaintext letters remains paired with its published
ciphertext letter. Unknown characters before, between and after the
fragments retain their observed length on the copper.

## If the alphabet is unknown

Let `r` give a letter's rank in a single permuted alphabet. At a given
key phase an additive cipher applies one translation to every letter.
If that translation fixes one letter, it fixes all letters. K4 has two
such fixed points, S at 33 and K at 74. For example, a period of 26
puts K at 74 in the same phase as E at 22, which turns into F.

With no omitted cells, **every period from 1 through 26** puts one of
these fixed points in the same phase as a changed letter. This holds for
all 26! common alphabets. Period 27 puts the 24 cribs at distinct phases
and can accommodate any observations. With one omitted cell, the exact
minimum compatible period drops to **14**.

For the lower bound, an omission can change phases in any of the 23 gaps
between successive observations. All placements within the same gap
give the same crib tests. An omission outside the observations changes
only the origin of the unknown key. For every cut at periods 1–13,
two letters sharing a phase violate either injectivity or the fixed-point
condition. At period 14 exactly six cuts pass these necessary tests. One
has the omitted cell immediately before engraved position 64. Number
the following alphabet from 0 to 25, add plaintext and key ranks
modulo 26, and read the ciphertext at the resulting rank.

| Parameter | Verified assignment |
| --- | --- |
| Common alphabet | `TKLVMRZDPJSUFBOWIYAHGXENQC` |
| Repeating key starting at engraved position 1 | `RMQJTSTISXVKSV` |

This assignment reproduces all 24 public letters. The seventh key
letter can be replaced by any letter without touching a crib. It affects
positions 7, 21, 35, 49, 63, 76 and 90. The witness was found by
eliminating each phase shift between pairs of observations, solving the
rank equations modulo 2 and 13, and selecting a solution with distinct
ranks. Direct decryption verifies the upper bound.

Using seed 70831, 132 of 199 full ciphertext shuffles retain a period-14
cut passing the same pair tests. These 132 are an upper bound on the
number of feasible shuffles. The very first shuffle admits a verified
full assignment, with alphabet `FXIGMQZDKNAUSEYCVBHLTWPJOR`, key
`ZYPLNSDKCRJSCR` and one missing cell before position 23. K4's fit
therefore gives little reason by itself to prioritize these invented
alphabet orders. For a common-alphabet Beaufort rule at one phase,
the map is an involution: if P maps to C, then C must map to P.
Injectivity and this reversal condition also rule out periods 1–11
with at most one omitted cell.

## If the alphabet is ordinary or KRYPTOS

Choose the plaintext and ciphertext alphabets independently and compute
either the difference or sum of their ranks. The number of distinct
required shifts across the 24 cribs ranges from 12 to 16 over the
eight conventions. The historical additive convention with KRYPTOS
on both sides needs 16. Any key with at most 11 distinct shifts is
excluded even if its phase can jump, repeat or reset arbitrarily.
In 20 of 199 shuffles the minimum over the eight conventions is at
most K4's 12.

Under a repeating key, checking zero, one or two omitted cells gives
no fit at any period through 26. With three omissions there are two
fits, both at period 26. One places all three before position 23 and
compares positions 22 and 71. The other places all three before
position 74 and compares positions 25 and 74. Each fit has just one
same-phase equality among the 24 observations.

Alphabet choice matters here. With an unrestricted common alphabet and
free selection of shifts at each position, the exact minimum for the
additive rule is four. Position 33 requires zero, while the three
occurrences of E turn into the distinct letters F, G and Y, each needing
a different nonzero shift. The alphabet `TSRALVCPKZDMJEGYBOFHUNQWIX`
attains the bound with shifts 0, 1, 2 and 5. This construction specifies
no schedule on the 73 unknown letters.

Run `python3 experiments/material_clue.py` to reproduce the screen,
the K2 correction, the K4 and shuffled witnesses, and the controls.
[Experiment](../experiments/material_clue.py)
