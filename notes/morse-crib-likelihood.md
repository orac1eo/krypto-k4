# Predicting the second ciphertext fragment from the first

If a timed Morse signal selects three substitution tables, how much probability
does the model give the observed ciphertext for BERLINCLOCK after seeing
EASTNORTHEAST? Both plaintext fragments and their positions are given. The
observations being predicted are the eleven *ciphertext* letters. This is a
retrospective test of a family already explored using both clues.
[K4 observations](sources.md) · [Stage 9 signal model](morse-selectors.md)

Draw three independent uniform permutations of A–Z, one for dot, dash and
silence. The reference model draws each ciphertext letter independently and
uniformly from A–Z. Write LR(A) and LR(B) for the probability ratios for
positions 22–34 and 64–74 respectively. Then LR(AB) / LR(A) compares the
two models' predictions of the second ciphertext fragment after seeing the
first. Values below one favor the uniform reference for that observation.

| Morse source | Word-gap probability | LR(A) | LR(B) | LR(AB) | LR(B given A) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Independent uniform letters | 0 | 0.09550 | 0.42468 | 0.002428 | 0.02543 |
| Independent uniform letters | 0.2 | 0.07874 | 0.38965 | 0.001724 | 0.02189 |
| Independent training-corpus letters | 0 | 0.06200 | 0.42205 | 0.001510 | 0.02435 |
| Independent training-corpus letters | 0.2 | 0.04910 | 0.37544 | 0.001013 | 0.02062 |
| K3 plaintext, both directions, all 5,830 full windows | 0 | 0.05657 | 0.42807 | 0.009055 | 0.16005 |

Under the independent-letter sources the actual second ciphertext fragment is
39–48 times less probable than under the reference. Restarting the same Morse
model with fresh keys and a fresh source at the second fragment would give it
17–18 times as much probability as carrying the keys and signal through from
the first. The finite K3 source fares better, but still puts only 0.16 times
the reference probability on that fragment. The averaging includes every K3
offset where the whole message fits, including offsets later contradicted by
the cribs. Choosing the one joint fit after seeing the answer would change
the question.

## Where the probability goes

Reveal the second fragment from left to right. Under uniform source letters,
plaintext R at 66 producing P is 4.61 times as probable as a fresh uniform
letter, given everything revealed so far. The same R/P pair occurred at 28.
At position 73, plaintext C producing P has only 0.0256 times the reference
probability. Its state must differ from the states of both C/M at 70 and R/P
at 28 and 66. With finite K3 the largest penalty instead comes at 69, where
N produces T immediately after I produced T. Its incremental ratio is 0.0514.
The program prints all eleven factors in order. Their product is the final
column above.

## Summing the signals and keys

Each source letter generates a tile consisting of its Morse signal and a gap.
A dot, a dash and an intra-character silence last one, three and one units.
Choose a three-unit gap by default, or a seven-unit gap with the probability
in the table. Each orientation has prior probability one half for the entire
message. For the independent sources, sample the first observed time from
stationary traffic. A tile of probability p and length L supplies each of
its L starting offsets with mass p / E[L]. This permits both published
fragments to start inside a mark or a gap. The training frequencies are the
single-letter marginals of the Stage 5 trigram counts. They affect the
Morse key source only. [Timing standard](https://www.itu.int/rec/R-REC-M.1677-1-200910-I/en)
· [Training corpus](language-data.md)

Keep a probability for each remaining tile suffix. Within a tile, consume
one unit. At its end, distribute the mass over new letters and gaps.
Advance freely through the 29 intervening units. At crib sites, split
paths by state and keep a partial permutation per state. An incompatible
pair has probability zero. An already assigned matching pair has probability
one. A new pair in a table with d assigned pairs has probability
1 / (26 − d). These factors integrate out every complete substitution key.
The calculation exhausts the possible paths and sums their weights in
floating point. A small two-letter test enumerates all eight key triples,
transmitted letters, gap choices and initial offsets independently.

The analysis uses only ciphertext at the 24 clue positions. Each ratio
depends on the stated source and key priors. It gives neither posterior
odds for the historical mechanism nor independent validation of a hidden
K4 plaintext letter. Correlated keys, intentional source alignment or a
different source law would need their own predictive calculation.

Run `python3 experiments/morse_crib_likelihood.py`.
[Implementation](../experiments/morse_crib_likelihood.py) ·
[Finite enumeration tests](../experiments/test_morse_crib_likelihood.py)
