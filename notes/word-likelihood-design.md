# A lexical likelihood with unknown word boundaries

The fourgram recovery artifact contains four incorrect readings that score
above their known source passages. Some errors replace one letter inside
a longer word. A lexical diagnostic can test information beyond four-letter
contexts while allowing names and words absent from the training books.
The following model is specified before evaluating its ranking of those
readings.

Train word counts on ASCII-letter runs from the same three pinned books,
skipping each book's first editorial line. Uppercase the tokens. Draw
successive words independently. Give each token a mixture probability
of 0.99 times its empirical frequency and 0.01 times an escape model.
The escape model draws a positive geometric length with mean equal to the
training token mean, then draws independent uniform letters. Every string
has positive probability. The escape weight is a fixed modeling choice,
with no optimization against the recovery results.

Concatenate tokens without spaces. A 97-letter passage begins at a random
letter of the stationary token stream, so its first token is length-biased
and its starting offset is uniform inside that token. Its last token may
continue after the passage ends. Sum probabilities over every possible
segmentation, initial offset and final continuation. Dynamic programming
uses empirical token probabilities and precomputed prefix and suffix
masses. A separate term covers an entire observed passage contained within
one token. The geometric escape model supplies closed-form masses for
these censored cases.

The score is the log probability of the entire unspaced passage. Within a
candidate set sharing the same public fragments, conditioning on those
fragments divides every probability by the same constant. Thus comparison
of the complete likelihoods is valid without inventing a word-level rule
for removing the known letters from the score.

This is a unigram token model. It learns lexical frequencies and word
boundaries, with no syntax or relation between adjacent tokens. Uniform
escape spelling can penalize a plausible unseen name more heavily than a
familiar word. The stationary boundary model prevents forced complete
words at either edge, but the three-book vocabulary and fixed mixture
remain modeling assumptions.

Evaluate all saved fourgram-recovery candidates, including correct ones,
and report each candidate-minus-truth score. Also score the existing
single-letter and shuffled-text controls using unchanged samples and
seeds. These are retrospective diagnostics on an already inspected set.
They provide no independent estimate of an optimizer's recovery rate under
the new objective. A later search benchmark must be reported separately.
