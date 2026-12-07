# A stationary word-bigram model

This specification fixes the model before evaluating saved candidate
rankings. It extends the unigram word renewal model with adjacent-token
context while retaining the same training books, ASCII tokenization,
escape distribution and stationary treatment of incomplete edge words.
The escape probability is 0.01 and the unigram backoff weight is 0.1.
These values are fixed without fitting recovery outcomes.

Close the token sequence of each training book into a cycle by adding its
last-to-first transition. This makes every word's outgoing and incoming
bigram counts equal its token count. Let f(v) be empirical token frequency
and Q(w,v) the empirical conditional bigram frequency. From known state w,
the transition probability to known word v is

```
(1 - epsilon) * ((1 - lambda) * Q(w,v) + lambda * f(v)).
```

Transition to the escape state has probability epsilon. From the escape
state, the next known word follows (1-epsilon) f(v), and another escape
has probability epsilon. The stationary token distribution is therefore
(1-epsilon) f(v) for known words and epsilon for escape. Escape token
length is positive geometric with the empirical mean length, and its
letters are independent uniform draws. The mean length of the stationary
mixture remains the corpus mean.

Observed strings start at a random stationary letter. A suffix of an
initial known token must retain that token's identity when scoring the
continuation. Dynamic programming sums all complete matching tokens and
censored final prefixes. Sparse conditional-row contributions modify
a shared unigram term; an escape recurrence sums all possible escape
lengths. An additional initial term accounts for observations entirely
inside one token. The score is the full-string log probability.

Validation will independently enumerate small finite Markov token streams
and starting offsets, check normalization over every short binary string,
and verify that lambda=1 reproduces the existing unigram lexical model.
Saved Stage 29 errors and the earlier 24 fourgram recovery candidates will
then receive retrospective scores. New recovery capability requires a
separate search benchmark.

## Implementation and mathematical checks

The pinned three-book token stream gives 453,625 transitions and 195,487
distinct ordered token pairs. The cyclic construction introduces exactly
three last-to-first transitions. The serialized fixture uses integer word
indices into the lexicographically sorted unigram vocabulary and occupies
2.8 MB. Its SHA-256 digest is
`1ad41e3bfdfe38f5cdf6c8639fe0dbd86ac22d13ccab52179f7b7d8f4624db50`.
The loader verifies the archive and unigram-fixture hashes and verifies
that both bigram marginals equal the unigram counts. The dynamic program
computes conditional rows on demand, iterating over whichever is smaller
between a word's successor list and the currently matching tokens.
[Bigram fixture](../data/english-word-bigrams.json)

An independent test enumerates stationary finite Markov token streams and
all initial offsets for every binary string of lengths one through five.
The resulting probabilities agree with the scorer. Additional tests sum
every binary string of lengths one through six to one under the escape
mixture. Setting lambda to one reproduces the original unigram lexical
model. Pure escape reproduces uniform independent letters. Nonstationary
bigram counts are rejected. [Tests](../experiments/test_bigram_lexical_model.py)

## Retrospective comparisons

All 19 incorrect candidates in the earlier 24 fourgram recovery arms score
below truth. The other five are exact and tie. Among the nine Stage 29
validation passages, both the native and refined endpoints were rescored,
giving 18 candidates. Thirteen equal truth. Four incorrect candidates
score below truth, and one still scores above it. The separate Stage 28
single-letter failure also remains above truth.

| Saved failure | Unigram candidate minus truth | Bigram candidate minus truth |
| --- | ---: | ---: |
| Stage 29 trial 7, Whitman at 271,084 | +2.406446 | +1.938593 |
| Stage 28 trial 10, Whitman at 338,855 | +0.000352150 | +0.000029553 |

The first error changes the two D letters in `SEEDPRESERVD` to M, producing
`SEEMPRESERVM`. The second changes the final Y in `UNFALTERINGLY` to X.
The fixed adjacent-token model reduces both margins but still prefers
those errors. Its finite training vocabulary, uniform escape spelling
and short token context remain possible sources of misspecification.
No parameter was adjusted after inspecting these comparisons.
[All 43 comparisons](../data/bigram-lexical-diagnostics.json)

Stage 29's passages had already been evaluated and inspected when this
model was specified. These results therefore measure retrospective
ranking, including known failures. They do not establish recovery under
a search optimized for the new objective. The model remains separate
from the frozen unigram scorer used by the active K4 search.

Run `python3 experiments/bigram_lexical_model.py`. Add
`--archive /path/to/gutenberg.zip` to regenerate the pinned bigram counts
and `--save data/bigram-lexical-diagnostics.json` to save the comparisons.
[Scorer and sparse dynamic program](../experiments/bigram_lexical_model.py)
