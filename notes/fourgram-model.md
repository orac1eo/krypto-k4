# A conditional fourgram score

Three of the four incorrect readings from Stage 16's true-rank controls
score higher than their actual plaintext under the trigram objective. We
therefore tested one fixed extension to four-letter windows. The model
uses the same three training books, preprocessing and pinned archive as
the trigram model. No evaluation text enters its counts.
[Corpus provenance and archive digest](language-data.md)

For a fourgram abcd, let n be the training count of all fourgrams beginning
abc and k the count of abcd. Its conditional probability is

```
P(d | abc) = (k + 0.5) / (n + 13).
```

Each log probability is multiplied by 1,000 and rounded. A text's score
sums four-letter windows touching at least one unrevealed position. This
smoothing rule was fixed before examining the comparison results. The
three books supply 1,947,758 fourgrams. The fixture stores 26 next-letter
counts per row, with prefixes and suffixes in alphabetical order.

## Saved recovery candidates

The four diagnostic passages are the Carroll samples. Their exact Stage 16
ciphertexts, keys, truth and eight returned readings are saved separately.
Under the fourgram score, the truth beats all eight incorrect readings.
The following score differences are candidate minus truth, divided by 1,000.

| Trial | True observed ranks supplied | First feasible placement |
| --- | ---: | ---: |
| 0 | −25.218 | −62.934 |
| 1 | −41.949 | −98.354 |
| 2 | −15.861 | −107.096 |
| 3 | −8.005 | −130.079 |

This fixes the ordering on the candidates that motivated the experiment.
It has not yet tested recovery with a fourgram optimization objective.
The Carroll comparison is a development diagnostic and does not estimate
performance on newly generated adversarial candidates.
[Saved candidate texts and keys](../data/two-carry-control-readings.json)

## Other-author checks

For each of the remaining eight passages from Edgeworth and Whitman, change
one randomly chosen hidden letter to a different letter. Independently
permute the letters at all hidden positions, preserving the revealed letters.
Seeds are 19013 through 19020. Both the trigram and fourgram objectives rank
the original above its single-letter corruption and hidden-letter shuffle
in all eight cases. These controls establish basic discrimination on those
samples. They give no measured advantage to either objective, and random
corruption is easier to distinguish than optimized cipher-compatible texts.
The eight passages have appeared in earlier repository experiments. They
were held out specifically from the Carroll scoring diagnosis.

Run `python3 experiments/fourgram_model.py` for all comparisons. To rebuild
the count fixture, download the archive linked in the corpus note and run
`python3 experiments/fourgram_model.py --archive gutenberg.zip`. The builder
verifies the existing SHA-256 pin before reading any book.
[Implementation](../experiments/fourgram_model.py) · [Formula and window tests](../experiments/test_fourgram_model.py)
