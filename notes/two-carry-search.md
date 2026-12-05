# Searching the unused alphabet letters

The two-counter construction admits 2,712 labelled schedules. Multiplying
both alphabet ranks and every shift coefficient by a unit modulo 26
preserves the cipher. Taking the lexicographically smallest coefficient
triple in each unit orbit leaves 226 representatives. The search uses the
first feasible component placement for each representative and varies only
the unobserved letters within its two alphabets.

This is a restricted recovery pilot. Equivalent complete cipher families
have the same unit representative, but independently chosen first component
placements need not transform into one another. The pilot therefore covers
226 particular placements. It does not optimize all placements from the
original 2,712 schedules.

Each representative receives three randomized restarts of 3,000 swap
proposals, for 2,034,000 total proposals. A proposal exchanges two unused
letters in one alphabet. Every rank occupied by an observed letter stays
fixed. The acceptance temperature decreases from 3,000 to approximately
60 in the integer trigram score units. The seed for representative index j
is 16013+j. Scoring includes only trigrams touching an unknown plaintext
position. Every reported result is checked against the clues and all 97
ciphertext letters.

## Results

The best score is −229.892, using periods 12 and 67 and coefficients
(1,22,15). Its complete reading is

```
IUQWZEDFJOBYHEGYANYREEASTNORTHEASTIJPCGRYPINAPSTTEDAHYMBEPEQUADBERLINCLOCKORMYAGUMOTGANDHIRODQGOO
```

The highest ten readings, their full alphabets, schedules and search budget
are saved in [the result file](../data/two-carry-search.json). The displayed
score divides the integer optimization score by 1,000. Optimizing the
unused letters produces recognizable fragments such as GANDHI inside an
otherwise incoherent message. Those fragments were selected by a language
objective over many free assignments and supply no independent validation.

The best score remains below the twelve earlier English controls with the
K4 clues inserted, whose scores range from −195.175 to −166.104. That
comparison gives a text-quality reference. A test of the full model also
needs calibrated recovery performance and a matched null search.

Four natural-English plants with the true schedule supplied recovered
251 of 292 hidden letters when supplied the true observed ranks, and 85
of 292 with the first fitted placement. Neither arm recovered a whole
message. This budget and placement restriction can miss the truth even
when the mechanism is correct. The K4 score consequently cannot exclude
the full two-counter family. [Conditional controls](two-carry-controls.md)

Run `python3 experiments/two_carry_search.py`. The optional `--restarts`
and `--proposals` arguments change the budget. The default budget reproduces
the recorded top ten. [Search implementation](../experiments/two_carry_search.py)
