# A lexical likelihood for unspaced passages

A fixed word model ranks all 19 incorrect readings saved by the fourgram
recovery experiment below their corresponding source passages. The five
exact recoveries tie by construction. This is a retrospective comparison
of saved candidates, using the model specified in the
[design record](word-likelihood-design.md). No recovery search has yet
optimized this lexical objective.

## Training and token probabilities

The source is the same pinned NLTK Gutenberg archive used for the character
models. We train on Emma, The Wisdom of Father Brown, and Moby-Dick. After
omitting the first editorial line of each book, uppercase ASCII-letter
runs become tokens. This produces 453,625 tokens and 21,260 distinct words,
with mean token length 4.293782309176081. Punctuation and apostrophes split
tokens. [Corpus provenance](language-data.md)

A token has probability 0.99 times its empirical training frequency plus
0.01 times an escape distribution. The escape distribution draws a positive
geometric length with the same training mean, then uniform independent
letters. Every spelling therefore has positive probability. The escape
weight 0.01 was fixed before evaluating the diagnostic. The token sequence
is independent, so this model captures lexical spelling and frequency
without modeling word-to-word syntax.

The count fixture is 266 KB. Its SHA-256 digest is
`01070124c94bd7d8c6c0a40ddd40cdc0ec8e0863435e0a4bb3aeb2b305357cba`.
The fixture records the archive hash, training titles, tokenization rule
and escape weight. Prefix and suffix masses are cached in sparse mappings. A sparse word trie
finds complete token prefixes, while a geometric recurrence sums escape
tokens without enumerating every possible length.
[Word counts](../data/english-words.json)

## Unknown boundaries and incomplete words

Concatenate the tokens without spaces, and start observing at a stationary
random letter. A token of probability p and length L has L possible starting
offsets, each with mass p divided by the mean token length. The first and
last observed letters can therefore lie inside words.

Let S(s) be the total token probability of words ending with s, and T(s)
the total token probability of words beginning with s. At a token boundary,
the probability B(x) of an observed string x is T(x) plus the sum of
p(w) B(rest) over all proper nonempty prefixes w of x. Set B(empty) = 1.
The stationary observation probability is the sum of S(first) B(rest)
over every nonempty prefix first, divided by the mean token length, plus
the mass of observations that lie entirely inside one token and end before
its boundary. A window ending exactly at a token boundary belongs to the
first sum, avoiding double counting.

For an escape token, the prefix and suffix mass for a specified string of
length n is 0.01 times (1−lambda)^(n−1) times 26^(−n), with lambda equal
to the inverse mean length. The no-boundary stationary contribution is
0.01 times (1−lambda)^n times 26^(−n), since lambda times the mean is one.
These closed forms include arbitrarily long unobserved continuations.
Dynamic programming sums every segmentation. The score is the natural
logarithm of the resulting probability.

Candidates for one ciphertext share the same public letters. Conditioning
the model on those letters divides their complete-text probabilities by
the same constant, so full likelihoods can be compared directly.

## Saved-candidate and corruption diagnostics

The four earlier incorrect readings with superior fourgram scores all
receive lower lexical likelihood than their source passages.

| Trial | Sample | Candidate minus truth, log likelihood |
| --- | --- | ---: |
| 3 | Carroll at 94,102 | −10.393 |
| 4 | Edgeworth at 86,675 | −34.584 |
| 7 | Edgeworth at 606,725 | −12.511 |
| 10 | Whitman at 338,855 | −23.170 |

All 19 incorrect candidates across the 24 saved search arms have negative
differences. The same eight single-letter corruptions used in the fourgram
diagnostic also have lower scores than the source passages. The reductions
range from 0.251 to 26.111 log units. All eight hidden-letter shuffles score
lower, by 132.517 to 175.372 log units. Samples, positions and seeds are
unchanged. [All comparisons](../data/lexical-diagnostics.json)

The passages and errors were inspected before implementation. The fixed
model specification prevents parameter fitting to individual mistakes,
but these comparisons remain retrospective. Search under this objective
may produce new high-scoring errors. Uniform escape spelling can also
penalize rare names, foreign words or novel technical terms. A separate
recovery benchmark is required before changing claims about solvability.

## Reproduction and mathematical controls

Run `python3 experiments/lexical_model.py` for the saved comparisons. Add
`--archive /path/to/gutenberg.zip` to rebuild the pinned counts and
`--save data/lexical-diagnostics.json` to save results.

An independent toy test enumerates token streams and every initial offset
for all binary strings of lengths one through five. Their stationary
probabilities agree with the dynamic program. Additional tests sum every
binary string of lengths one through six to verify normalization with the
escape mixture. Setting the escape weight to one gives exactly the uniform
independent-letter probability for every string. [Implementation](../experiments/lexical_model.py)
· [Independent enumeration tests](../experiments/test_lexical_model.py)
