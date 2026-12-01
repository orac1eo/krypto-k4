# Morse character onsets in transmission time

A dot occupies one time unit and a dash three. The silence within a character lasts one unit. Successive characters have a three-unit gap, or seven at a word boundary. These ratios were in the international telegraph regulations four decades before Kryptos was installed. We assign one K4 letter to each unit, including silences, and restart at the first unit of each Morse character. This is a hypothesis about an imagined transmission of the copper marks. The 14 exposed tracks are the input, each rendered independently in both directions. [1949 ITU Telegraph Regulations, art. 34 §4, nos. 249–253](https://search.itu.int/history/HistoryDigitalCollectionDocLibrary/4.30.43.en.100.pdf#page=52) · [Track sources](morse-sources.md)

## A timing contradiction independent of the inscription on the plates

Count a possible restart only at a K4 position whose preceding plaintext letter is known. This leaves positions 23–34 and 65–74. The Stage 8 feedback cipher needs at least seven restarts across these two intervals. The shortest Morse cycle is a dot followed by a letter gap, four units in total. Starts that far apart can occupy at most three of the twelve positions in the first interval and three of the ten in the second. Six places cannot accommodate seven starts. This proof also holds if any letter gaps are widened to word gaps, whichever strip is used, and even if independent strips are joined with normal Morse spacing. [Feedback equation and seven-start witness](word-feedback.md)

The two feedback tables are arbitrary permutations. At a reset the cipher uses the first table. Elsewhere it uses the second table plus coefficients times the preceding plaintext and ciphertext ranks modulo 26. Requiring a minimum separation of three already suffices for an exact contradiction. The table counts settings across both coefficients and all four rank-order pairs. Each section is free to place starts wherever possible at the indicated separation. The rows omit positions 22 and 64, which have unknown predecessors.

| Minimum distance between starts | Settings fitting the first fragment | Settings fitting both |
| ---: | ---: | ---: |
| 2 | 222 | 10 |
| 3 | 49 | 0 |
| 4 | 40 | 0 |

Morse timing has a second consequence. Every character has odd duration, since its marks have odd duration and there is one internal gap between consecutive marks. Adding the following odd gap gives an even interval between character starts. All starts therefore share one positional parity. Even starts alone admit zero feedback settings. Odd starts alone admit three, each requiring starts at both 27 and 29. The solver checks the same-parity relaxation even when spacing is ignored. A separate test assigns the two substitution tables while enumerating the boundary choices directly and recovers the same three settings and the same spacing-three exclusion.

## Fit on EASTNORTHEAST and transfer to BERLINCLOCK

For each finite strip, place the first letter of a test window at every possible unit, retaining only windows contained in the strip. At each site the phase is the number of elapsed units since the latest character onset. A window can begin midway through a character. The primary reading uses three units at each intergroup gap because the source data do not assign word-gap classes. The longest tracks, FORCES and INTERPRETAT, are each 79 units long. None can cover all 97 K4 letters under this timing.

Nine tracks cover the 53 positions from 22 through 74. Together they give 258 labelled placements including direction. The following comparisons fit on positions 22–34. Positions 64–74 are public and enter only the transfer check.

- **Additive key at each phase.** Test the eight Stage 8 arithmetic conventions. Of 2,064 settings, 196 agree with training. Each of the 196 fixes six to eleven target letters, and every setting makes at least one incorrect prediction. Eighty-four predict all eleven. The best recover only two. For example, taking unit 18 (zero-based) of the FORCES track in source direction as position 22, ordinary Beaufort predicts `WNFPRRILFVK`. The letters at 71 and 74 agree. A planted additive encryption on this same window recovers all eleven held-out letters under the same search.
- **Arbitrary substitution at each phase.** Training gives a partial bijection at each elapsed time. A ciphertext letter seen at the same phase in training fixes a target plaintext letter. An unseen ciphertext letter retains every unused plaintext label at that phase. There are 192 placements fitting training and 46 fitting both fragments. Of those 46, 25 fix no target letters from training and 21 fix just R at 66. Even across all 46 fits, each of the 29 gap positions 35–63 can take all 26 letters individually.

There is a ceiling on the second test's ability to recognize the mechanism. For a training-only inverse substitution to recover a target letter exactly, both sites must share a plaintext–ciphertext pair. The only such pair across the two fragments is R→P at 28 and 66. No division into phases could correctly forecast a second target letter under this model. In 98 of 99 trials which shuffled the complete groups within each track, at least one placement also fit both fragments and predicted the R. Each control preserved the group inventory and timed length of each strip and received the same 258 placements.

## If any intergroup gap may be a word boundary

As a sensitivity check, give every recorded gap its own choice of three or seven units. Four tracks can then span K4. They contribute 19,040 labelled full-length placements in total, including both directions and all offsets. Multiple labels can give identical phase patterns. This set deliberately includes gap choices that would divide the apparent English words in unusual places.

| Model | Training fits | Joint fits | Correct training-only predictions among joint fits |
| --- | ---: | ---: | --- |
| Eight additive conventions | 41,053 | 0 | Every training fit mispredicts a target letter |
| One arbitrary permutation per phase | 17,211 | 9,559 | 8,257 give none and 1,302 give only R at 66 |

Across the additive settings, 7,939 give a full eleven-letter forecast. The highest number of correct forecasts is two. Each of the 73 hidden positions can take any letter individually across the unrestricted permutation fits. The calculation carries every partial bijection on the public fragments to its exact single-site domain at the hidden position. Simultaneous choices at different positions can still constrain one another. An independent enumeration using age counters and pairwise constraints recovered the same 9,559 labelled fits, representing 5,737 distinct 97-position age sequences.

The photographs also show where two pairs of rows meet a plate seam.
Joining VIRTUA to LLY gives 101 units with three-unit group gaps.
Restoring the split S between INVI and IBLE gives 95 units. The ten
directed full-message windows in the first reconstruction admit three
phase-permutation fits. None predicts a withheld letter from training;
the additive model already fails on the first fragment in all ten
placements. [Photographs and uncertain edges](morse-sources.md)

Run `python3 experiments/morse_timing.py` for the comparisons and the 99 shuffles. Run `python3 -m unittest discover -s experiments -p test_morse_timing.py` for the timing, transfer, planted recovery and independent feedback checks. [Experiment](../experiments/morse_timing.py)
