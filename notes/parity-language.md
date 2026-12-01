# English checks on the parity trace

If a fixed, balanced partition of the alphabet produces the 97 observed
bits, can the sequence outside the cribs be distinguished from a shuffle?
The 24 crib letters name seven odd and six even letters. Completing the
odd half of a 13+13 partition requires choosing six of the remaining
13 letters. We give the 1,716 possible completions equal weight.

For each completion, project the Stage 5 English trigram counts onto the
eight possible binary triples. Estimate the probability of each next
bit conditioned on the two previous bits, adding half an observation to
each outcome. Within each of the three wholly hidden runs, score every
triple; no triple crosses a public letter. Average the 1,716 conditional
likelihoods with the partition held fixed throughout each message.
The score uses 67 triples in total. This is a binary second-order model
of the projected text. Longer-range English structure and uncertainty
about whether the partition is balanced are outside the test.

Of 199 shuffles of K4's hidden runs, **110 score at least as high as
the observed trace**. The shuffles keep the first two bits and the
inventory of each run. For controls, draw a true partition and apply it
to the hidden letters of each of the twelve independent passages. Only
two of those twelve genuine projected English samples rank in the upper
5% of their own shuffles. K4 gains little support from this statistic.
The controls also show that this short trace has low detection power at
that threshold. [Trace experiment](../experiments/parity_language.py) ·
[Training and evaluation texts](language-data.md)

## A consequence of the shortest two-row model

Both column numberings at period 16 in the two-row experiment require
`NRT` at positions 42–44. The training books have 607 occurrences of
`NR` and no `NRT` among 1,947,761 trigrams. The three held-out books have
372 instances of `NR` and no `NRT` among 1,343,399 trigrams. These counts
include sequences across word boundaries. For perspective, the known
K3 plaintext has two trigrams absent from the training books, `STX` and
`TXC`, both at its X separator. The forced group is linguistic evidence
against an ordinary prose reading of this particular period. The cipher
equations permit it. [Exact positional implications](parity-sprint.md)

Run `python3 experiments/parity_language.py` for the matched trace
controls. The book counts can also be reproduced with the pinned corpus:

```python
from zipfile import ZipFile
from english_model import HELD_OUT, TRAIN, archive_letters

with ZipFile("gutenberg.zip") as archive:
    for titles in (TRAIN, HELD_OUT):
        books = [archive_letters(archive, title) for title in titles]
        print(sum(len(book) - 2 for book in books),
              sum(book.count(b"NR") for book in books),
              sum(book.count(b"NRT") for book in books))
```

The snippet uses `PYTHONPATH=experiments` from the repository root.
