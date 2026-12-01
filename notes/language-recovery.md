# What an English trigram score can recover

How often would the top-scoring reading be right if we already knew the
Gromark primer and ciphertext alphabet? Together they reveal the sequence
of plaintext ranks. Each of the 24 crib letters names its rank wherever
it occurs. The remaining problem is a monoalphabetic substitution with
some mappings fixed. Actual K4 supplies neither of the two keys given
to this experiment.

We took twelve disjoint 97-letter windows from three authors excluded from
training. Each sample is used twice. The first version preserves the
original text at the K4 crib positions. The second inserts EASTNORTHEAST and
BERLINCLOCK there. Each has a paired control in which the 73 hidden letters
are permuted before encryption. Each pair shares its alphabets, primer,
known letters, hidden-letter inventory, optimizer seed and budget. The two
versions reuse the same passages. [Corpus and selection](language-data.md)

## Letter recovery in 12 passages

| Input | Hidden positions fixed by the given keys and cribs | Remaining positions correct by frequency | Remaining positions correct by trigrams | Passages recovered exactly |
| --- | ---: | ---: | ---: | ---: |
| Original English | 606/876 | 87/270 | 239/270 | 5/12 |
| Shuffled hidden letters | 606/876 | 87/270 | 25/270 | 0/12 |
| English with the actual K4 cribs | 680/876 | 63/196 | 167/196 | 4/12 |
| Shuffled hidden letters with the actual K4 cribs | 680/876 | 63/196 | 15/196 | 0/12 |

The frequency baseline assigns the most frequent unresolved ranks to the
most frequent available English letters. The optimizer scores the 75
overlapping trigrams that touch a hidden letter. The other 20 have
constant scores. Evaluating only the 67 trigrams entirely outside the cribs
also ranks the optimized English reading above its optimized shuffle in
all twelve pairs under either treatment. Those 67 trigrams are part of the
fitting objective. Exact agreement with the withheld letters measures recovery.

## An upper bound for this scoring rule

Start at the true answer and exchange two letter labels absent from the
cribs everywhere they occur. The result still satisfies every observation
with the same primer and ciphertext alphabet. If the swap increases the
score, a global maximizer must miss the original passage. The certificate
continues to hold if the search also varies the primer or ciphertext alphabet.

Seven original passages have such a witness, with 17 strictly better swaps
among them. Eight passages with the K4 cribs have a witness, with 20 better
swaps. For example, exchanging F and R in Carroll's sample at offset 13,443
changes six hidden letters and improves the score by 4.483 natural log units.
On these fixtures any global maximizer has an exact-recovery ceiling of
5/12 and 4/12 respectively. The fixed-budget search reached both ceilings.
For every incorrect English result its score exceeded the planted score.
This establishes a limitation of the objective on the specified samples.
It does not prove that each returned reading attained the global maximum.
[Recovery experiment](../experiments/language_controls.py)

## Search cost

Each run uses 12,000 pair evaluations. From a random assignment, take
the best improving exchange of two free ranks. Restart when no exchange
improves the score. For a swap, only trigrams containing one of the
two ranks can change. Their base-26 indices change by the difference in
the two letter codes times a precomputed positional coefficient.

On the first 97 letters of K3, the timing fixture scores 45 swaps across
75 trigrams. A representative run on a Core i7-10510U with CPython 3.12.3
took 0.632 ms per sweep for full rescoring and 0.056 ms for incremental
scoring, about 11 times faster. These are median kernel times over five
batches of 100 sweeps and exclude setup. The benchmark verifies identical
scores for every neighbor before timing. A faster kernel leaves the
exact-recovery ceilings unchanged. [Search and timing fixture](../experiments/gromark_search.py)
