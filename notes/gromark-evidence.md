# How much do the 24 K4 letters favor Gromark?

The model has a five-digit decimal primer and two independently permuted
alphabets. It advances one digit per letter from the start of K4. Bean found
39 primers compatible with the two public fragments and identified the
equivalent pair 26717 and 84393. We measured how often the same number of
primers survives on shuffled ciphertext and counted the keys behind each
primer. [Bean, §3](https://richardbean.id.au/papers/03_Bean_HistoCrypt2021.pdf#page=7)

## Shuffled ciphertext

Both experiments retain the 24 crib positions and their plaintext.
Each row comprises 199 independent permutations drawn from the indicated
inventory. Each draw starts from the original letters. The solver stops
upon proving the 39th fit. The first two bins are exact counts of trials,
and the last includes all counts from 39 upwards.

| Ciphertext letters permuted | Seed | Zero primers | 1–38 primers | At least 39 primers |
| --- | ---: | ---: | ---: | ---: |
| All 97 letters | 394199 | 3 | 33 | 163 |
| Only the 24 letters at crib positions | 394200 | 3 | 53 | 143 |

In both controls 196 of 199 shuffles admit at least one primer. A count
as large as K4's occurs in 82% and 72% of the draws respectively. The second
row conditions on the exact inventory of the 24 observed ciphertext letters.
[Shuffle and counting experiment](../experiments/primer_controls.py)

## Likelihood with uniform keys

One generative comparison uses the exact 24 observed ciphertext letters,
conditional on the published plaintext and its positions. Draw the primer
uniformly from 00000–99999 and choose both alphabet permutations independently
and uniformly. The observations use 13 distinct plaintext letters and 14
distinct ciphertext letters. For each primer, count every assignment of
distinct ranks to those labels that satisfies the 24 shift equations. Ranks
inside each connected component are fixed up to translation. Enumerating the
translations that keep both sides injective counts each assignment once.
The unused labels can fill the remaining ranks in any order.

The 39 positive counts range from 12,740 to 88,972 assignments per primer
and total 1,199,328. Write `(26)_k = 26! / (26-k)!`. The probability of the
observations under these key assumptions is
`1,199,328 / (100,000 × (26)_13 × (26)_14)`. Under independent uniform
ciphertext letters the probability is `26^-24`. The likelihood ratio is
**2.003**. The remaining 73 ciphertext letters do not enter this comparison.
Historically constructed alphabets, other cipher families, the process
that selected the clues and the choice to investigate Gromark would require
separate modeling. Neither shuffle row uses this independent uniform null.

## The most discriminating additional position

The 39 primers give exactly 38 distinct sets of full plaintexts for the K4
ciphertext and public cribs. For the known equivalent pair the two digit
streams sum to 10 at every position. Negating the plaintext ranks and
subtracting the ciphertext ranks from 10 carries every solution from one
primer to the other modulo 26. For each of the other 37 we constructed
a full reading and tested it under all 39 primers. Each reading fits its
own primer alone. The constructed texts are algebraic witnesses.

For every unknown position, we added each possible letter as a 25th equation
and counted which of the 38 families still have a complete pair of alphabets.
Take the largest surviving count over the possible answers at each position.
**Position 53 uniquely minimizes that worst case.** All 26 letters are
possible, yet any verified value leaves at most 19 families. K and S each
leave four, and E, I and T each leave five. For comparison, position 86 has
the smallest marginal letter domain (23 letters), but an answer there can
leave 31 families. These numbers measure the value of an independent clue
under this model. They supply no basis for guessing the letter at 53.
[Exact completion and single-letter experiment](../experiments/gromark_match.py)

## Checking a proposed reading

Run `python3 experiments/check_reading.py --reading TEXT` with 97 uppercase
letters or question marks. A question mark leaves a position open. The two
public fragments are always enforced. The command returns every compatible
primer over the full decimal keyspace. Pairwise digit constraints screen
primers before an exact test assigns relative ranks and packs the components.
On the 24 public positions, this screen reduces 100,000 primers to 1,040.
The exact test reduces 1,040 to 39.

The screen represents a set of primers as a Python integer with one bit
per primer. Each new stream column combines sets according to the decimal
recurrence. Equal-digit comparisons then use four bit planes for the ten
possible digits. This pays the cost of constructing the 97 columns once
across all the shuffled trials. A scalar implementation in the test suite
expands all 100,000 primers and compares the surviving identifiers one by
one. [Index](../experiments/primer_index.py) ·
[Scalar check](../experiments/test_primer_index.py)

In a separate control, twelve 97-letter passages all carry the authentic K4
fragments. The verifier receives each planted ciphertext and the same twelve
candidate texts. Without access to either alphabet or the primer it accepts
all twelve true readings, each with the generating primer alone. It rejects
all 132 other pairings. Shuffling the 73 hidden letters before encryption
gives 144 rejections in 144 pairings. None of the twelve passages fits the
actual K4 ciphertext. This experiment tests verification when a candidate is
supplied. [Candidate control](../experiments/check_reading.py)
