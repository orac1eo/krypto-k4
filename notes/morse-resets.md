# Restarting at the gaps between Morse characters

Take one K4 letter per visible Morse mark and restart the cipher at each
transcribed group boundary. The 14 continuous stretches of copper range
from 7 to 23 marks. None covers the 53
positions from the beginning of the first crib to the end of the second.
The photographs allow a direct fit on the first 13 known letters wherever
a fragment extends that far. A test across both cribs requires an assumption
about the absent continuation. [Photographs and transcription](morse-sources.md)

We tested repetition of each individual fragment. Every possible starting
mark and both directions were allowed, including starts inside a group.
The phase is the number of marks since the last character boundary, with
zero at its first mark. Reverse readings count from the other end of each
group. This model uses only group lengths. Across the 220 marks the search
has 440 labelled placements. Rotations of a periodic pattern and the two
directions can produce equivalent ciphers. No two fragments are joined.

## Additive shifts

For each of the eight ordinary or KRYPTOS alphabet and sign conventions,
the known plaintext and ciphertext determine the shift at each observed
position. At any two positions with the same phase the shifts must agree.
The first 13 letters alone fail every photographed schedule.

In fact they require a run of at least 11 marks even if every boundary
is free. Allow the first observed letter to fall anywhere within the key.
At each proposed key length, pick its first rank, split the observed
shift stream at any subset of later occurrences of that rank, and place
the resulting pieces into the key. The opening piece may begin anywhere;
the others must begin at slot zero. The shortest possible lengths are
as follows. Negating all key ranks leaves the equality test unchanged.

| Plaintext order | Ciphertext order | C − P | C + P |
| --- | --- | ---: | ---: |
| A–Z | A–Z | 12 | 11 |
| A–Z | KRYPTOS | 12 | 12 |
| KRYPTOS | A–Z | 12 | 12 |
| KRYPTOS | KRYPTOS | 12 | 13 |

The longest observed group contains eight exposed marks. Restoring a
ninth mark to the SOS distress signal would still fall short of eleven.
This argument uses no letter from BERLINCLOCK. [Earlier two-crib bounds](interrupted-key.md)

## A free substitution for each phase

A generalization gives each mark phase its own arbitrary permutation on
A–Z. Fit EASTNORTHEAST at 22–34. Freeze the observed plaintext/ciphertext
pairs in each phase. At 64–74 an already assigned ciphertext symbol
predicts its plaintext. For every unassigned symbol we also check whether
a bijection can extend to the observed second fragment.

| Search | Placements | Fit first fragment | Fit both | Letters of second fragment forced by first on the joint fits |
| --- | ---: | ---: | ---: | ---: |
| First fragment on finite photographed stretches | 128 | 15 | — | — |
| Both fragments on one finite stretch | 0 | — | — | — |
| Repeat one multi-group stretch | 424 | 40 | 0 | — |
| Repeat the eight exposed SOS marks as one group | 16 | 16 | 16 | 0 of 11 |

The surviving 16 placements all have the same phase equality pattern,
a period of eight. Repeating a complete nine-mark SOS prosign yields zero
first-fragment fits. Treating the three Morse letters separately as groups of
3, 3 and 3 also yields zero. After using *both* cribs, period eight forces
I at 36, N at 42, L at 47, E at 62 and L at 79. These are the
original period-eight predictions. For example, both position 22 and position
62 contain ciphertext F and their difference is 40. The prediction E at 62
disagrees with the F/O domain of the shortest interrupted additive keys.
This disagreement can distinguish the assumptions given an independent
observation at 62. [Earlier period-eight result](periods.md) ·
[Shortest interrupted keys](interrupted-key.md)

The first fragment has limited predictive power under this substitution
family. Its ciphertext inventory covers six positions of the second fragment.
Only the pair R → P at 66 appears with the same plaintext in the first
fragment, at 28. Whichever phases a source assigns, the trained tables
can correctly specify at most one of the eleven held-out letters. A fit
on both fragments counts consistency constraints beyond these direct
predictions.

For a quantitative comparison, choose a labelled placement uniformly and
choose all its phase permutations independently and uniformly. Given a
placement, repeated observations of the same mapping have probability one.
A new mapping in a phase with k occupied images has probability 1/(26 − k)
if its image is available. A conflict gives zero probability. Summing the
two-crib likelihoods across placements and dividing by the sum of their
first-crib likelihoods gives the held-out predictive probability, conditional
on the public plaintext. Relative to 11 fresh independent uniform ciphertext
letters, its ratio is **0.447**. Within the eight-mark branch alone the ratio
is 2.425. The aggregate uses the placement prior fixed before looking at
BERLINCLOCK.

## How often could the physical order distinguish a result?

Shuffle the complete Morse groups within each individual stretch. Each
shuffle preserves its group-length inventory and tests the same number of
placements. Of 199 shuffled source collections, 193 admitted only the 16
eight-mark placements and six admitted a seventeenth placement.

An exhaustive check covers all orders of each length multiset. Cyclic
rotations and reversals admit the same placements, so test one representative
per class and weight it by its number of distinct linear orders. Every
linear length order has equal probability under a uniform shuffle of the
individual groups. Twelve of the 13 multi-group stretches can never admit
both cribs, even after reordering. For SHADOW, 160 of the 6,300 orders fit.
Its photographed order fails. The probability that independent shuffles of
all 13 stretches likewise give no fit is exactly **307/315 (97.46%)** under
this control.

Finally, encrypt twelve held-out 97-letter passages carrying the literal K4
cribs. Draw a labelled fragment, direction and starting mark uniformly,
and draw independent phase permutations. Each generating schedule fits.
It predicts zero, one, two or three held-out letters in 1, 4, 6 and 1 trials
respectively. Across the source search, 1–26 labelled placements fit both
fragments. The generating collection's held-out predictive likelihood
exceeded all 39 within-fragment shuffles in only two of twelve trials.
A shuffled collection with no first-fragment fit received zero in this
comparison.
These synthetic ciphertexts measure the power of a test with the available
cribs and group lengths. [Passages](language-data.md)

Run `python3 experiments/morse_resets.py --plants --exact-orders`.
The unit tests compare the likelihood with an explicit enumeration of
permutation tables on a small alphabet, and the additive bound with
complete key and phase walks. [Implementation](../experiments/morse_resets.py) ·
[Tests](../experiments/test_morse_resets.py)
