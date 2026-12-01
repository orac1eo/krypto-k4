# English text for the Gromark controls

The language model uses three public-domain books from the NLTK Gutenberg
corpus. The twelve test passages come from three other authors. The source
archive is pinned to NLTK data commit
`5f09e470fe339e1a119dd174ca284129a3c7a5bb`.
[Corpus description](https://www.nltk.org/book/ch02.html#accessing-text-corpora)
and [source archive](https://raw.githubusercontent.com/nltk/nltk_data/5f09e470fe339e1a119dd174ca284129a3c7a5bb/packages/corpora/gutenberg.zip).

| Use | Author | Work | Letters |
| --- | --- | --- | ---: |
| Training | Jane Austen | Emma | 684,311 |
| Training | G. K. Chesterton | The Wisdom of Father Brown | 311,509 |
| Training | Herman Melville | Moby-Dick | 951,947 |
| Evaluation | Lewis Carroll | Alice's Adventures in Wonderland | 107,643 |
| Evaluation | Maria Edgeworth | The Parent's Assistant | 693,497 |
| Evaluation | Walt Whitman | Leaves of Grass | 542,265 |

For each book, drop the first line of editorial metadata and retain ASCII
letters in uppercase. Count overlapping trigrams within each training book.
This counts letters across word boundaries and gives 1,947,761 observations.
Each row in `data/english-trigrams.txt` contains the 26 next-letter counts
for a prefix, with both axes in alphabetical order. For a prefix seen
`n` times and a trigram seen `k` times, the score is
`round(1000 * ln((k + 0.5) / (n + 13)))`. The single-letter baseline
ranks candidate letters by the column sums of this same table of counts.

For each evaluation book of length `L`, take the 97 letters starting at
zero-based offset `floor(j * (L - 97) / 8)` for `j` in 1, 3, 5, 7. These
samples may start or end midword. The offset appears in each sample ID
in `data/english-windows.json`. All twelve samples are disjoint within
their respective books. The resulting comparison measures performance on
short passages of literary prose and verse.

The controls read both fixtures locally. To regenerate them, download the
linked archive as `gutenberg.zip` and run
`python3 experiments/english_model.py gutenberg.zip`. The builder checks its
SHA-256 digest, `2d3c3ab548c653944310f37f536443ec85d0a0ad855fcae217a0c9efdce2d611`.
