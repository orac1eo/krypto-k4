# Marginal English probability of the 18 letters propagated by K3

Take the K3 plaintext in International Morse, reverse the timed stream and start
at zero-based offset 2,143. The 97-unit schedule selects one substitution table
for dots, one for dashes and one for silence. The 24 published K4 letters fix
some inverse table entries. Applying those entries elsewhere determines 18 further
letters and leaves 55 positions open. [Schedule and recovery](../experiments/morse_k3_recovery.py)

| K4 positions | Forced off-crib positions and letters |
| --- | --- |
| 1–21 | 4 S, 16 A, 18 E |
| 35–63 | 36 I, 38 N, 39 O, 42 N, 43 S, 44 T, 46 K, 48 L, 51 N, 61 B, 62 O |
| 75–97 | 81 N, 87 K, 94 K, 97 T |

How much ordinary English text has those 18 letters in those particular places,
given the two cribs? Let F specify the 18 propagated letters and B the 24 cribs.
The statistic is ln P(F | B). It sums over every way to fill the 55 empty
positions. It ignores the remaining equality and injectivity constraints of the
three substitutions. Consequently the mass includes texts incompatible with
the actual cipher. The test uses the same training counts as the trigram
optimizer with a different statistic. [Corpus and normalization](language-data.md)

## Computing the probability

Each trigram count receives an addend of 0.5. The transition from a,b to b,c
has probability proportional to the smoothed count of abc among all 26
continuations of ab. The initial pair ab has probability proportional to
the sum of its 26 smoothed counts. Use the resulting probabilities directly
without rounding their logarithms.

Keep one weight for each of the 676 possible most recent letter pairs.
To advance one position, multiply each weight by each allowed next-letter
probability and sum contributions to the same new pair. At an observed
position accept only its required letter. This gives P(F and B) with
42 masked letters and P(B) with 24. Their ratio gives the statistic before
taking the natural logarithm. The program compares its forward calculation
with explicit enumeration of every reading and every observation mask
of length five on a two-letter alphabet.

## Matched ciphertexts

The primary control fixes the K3 schedule, the K4 ciphertext at the 24 crib
sites, and the ciphertext inventory in each of the three states. Uniformly
shuffle the other ciphertext letters within their respective states, then
propagate exactly the same table entries. This preserves the number and
multiset of the 18 newly forced letters. Their positions can change.
The seed 92143, 999 trials and the primary statistic were set before the run.

A second control also fixes the 18 positions. Among those positions shuffle
the propagated letters within each state, using seed 92144. As a corpus
sensitivity check, retrain the same model on the three authors withheld
from Stage 5 training and score the identical masks under it. These two
comparisons followed the first partial result. The texts were viewed in
Stage 5, so the second set of authors is a test of sensitivity to
wording and style rather than fresh K4 evidence.

| Training authors | Control | K4 ln P(F given B) | Median shuffle | Shuffles at least as high |
| --- | --- | ---: | ---: | ---: |
| Austen, Chesterton, Melville | Within state | −53.234 | −58.631 | 32 / 999 |
| Austen, Chesterton, Melville | Fixed sites within state | −53.234 | −57.871 | 36 / 999 |
| Carroll, Edgeworth, Whitman | Within state | −53.552 | −58.596 | 29 / 999 |
| Carroll, Edgeworth, Whitman | Fixed sites within state | −53.552 | −57.973 | 35 / 999 |

Conditional on both cribs, the three intervening regions are independent
in the order-two language model. Each crib supplies at least two adjacent
known letters that isolate its past from its future. Under the primary
training model the contributions from positions 1–21, 35–63 and 75–97 are
−7.249, −31.661 and −14.324. In the fixed-site control the respective
medians are −8.347, −36.114 and −12.788. The middle interval contributes
the largest improvement over its median. The tail falls below its median.

The enforced letters sit more naturally among the public words than they
do in most of these matched ciphertexts. The counts apply to the fixed
schedule, offset and statistic. Selection of the K3 source, direction,
timing, three-state mechanism and language tests across the wider research
program has no multiplicity adjustment here. No plaintext letter has been
verified independently by this comparison.

Run `python3 experiments/morse_k3_likelihood.py` for the primary corpus.
Add `--corpus gutenberg.zip` to score both corpora from the pinned
archive. The independent whole-message calculation and the product of
the three regional probabilities agree on the K4 reading.
[Implementation](../experiments/morse_k3_likelihood.py)
