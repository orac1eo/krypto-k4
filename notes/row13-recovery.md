# Recovering a split-row alphabet and a 16-position key together

The public parity observation suggests placing the plaintext letters in
two rows of 13. The corrected ciphertext parity selects the row. Within
the row, subtract a periodic shift from the ciphertext's column. We
supply the key length 16 and try both column numberings: adjacent pairs
and residues modulo 13. The row membership of unobserved plaintext
letters, both row orders, all shifts and the choice of numbering remain
unknown to the search. [Model and first feasible periods](parity-sprint.md)

## Search

Each public letter supplies an equation between a letter column and a
shift phase. Connected components fix relative columns. Their translations
must keep distinct letters in the same row apart. The 24 K4 cribs cover
all sixteen phases. Fix the first component's translation to zero, since
adding a common value to every column and subtracting it from every shift
preserves the reading. Enumerate all remaining translations. A translation
choice fixes the plaintext slot, though often not the letter, at every
position. On K4 there are 2,072 such choices for each numbering.

We rank all choices of shifts before searching the free letter labels. For
each trigram touching an unknown position, its slot pattern specifies some
letters and may specify equal or distinct missing letters. Average its
training probability over assignments of the free letters consistent
within that trigram. Rank each shift vector by the sum of these local log
averages. Separate trigrams can use different assignments at this stage.
Keep the top 16 vectors across the two numberings. For each, spend 4,000
pair-swap evaluations fitting one shared alphabet with the Stage 5 trigram
table. Forward encryption of each returned reading checks all 97
ciphertext letters. [Search](../experiments/row13_recovery.py) ·
[Scoring corpus](language-data.md)

## Known-answer trials

The twelve 97-letter passages come from the same held-out books used for
Stage 5. Insert the literal K4 cribs. Generate a random alphabet under
which each named crib letter has its observed K4 row, and generate a
random length-16 key. Alternate the true column numbering between
trials. The search receives only the ciphertext and crib positions and
letters. Each paired negative shuffles only hidden plaintext letters
within their original row before re-encryption with identical keys.
These shuffles retain letter counts, cribs, the complete corrected parity
trace and all shift geometries admitted by the public letter pairs.

| Input | Hidden positions forced before scoring | Correct among remaining positions | Entire readings exact | Trials with a true slot pattern in the shortlist |
| --- | ---: | ---: | ---: | ---: |
| English with K4 cribs | 202 / 876 | 645 / 674 | 4 / 12 | 12 / 12 |
| Paired hidden-letter shuffle | 190 / 876 | 170 / 686 | 0 / 12 | 1 / 12 |

The English winner scored above the paired shuffled winner in every
trial. All eight wrong English winners also scored strictly above the
true reading. The fully held-out letters record recovery; the trigram
score alone can favor a wrong but algebraically valid assignment.

## Actual inscription

Seven hidden letters agree across both numberings and all compatible
keys. These include NRT at positions 42–44. Its count in the three
training books is zero among 1,947,761 observed trigrams. The best search
reading, including all known letters, has score −263.459 in natural log
units. Eleven of twelve synthetic shuffled winners score at least as
high. On K4 itself we kept all 24 crib-site ciphertext symbols, the full
letter inventory and each position's corrected parity. We permuted only
the 73 hidden ciphertext letters within their two raw-parity groups.
All 19 controls retain the same 4,144 shift geometries. Fifteen score
at least as high as the inscription under the identical search, with
winning scores ranging from −271.571 to −245.638. The CLI prints the
full K4 reading, both row alphabets and the
sixteen shifts so the result can be checked or challenged.

The time budget covers every compatible shift vector and a bounded
search of free letter assignments. A higher-scoring assignment outside
the shortlist could exist. Applying the same attack at period 19 would
also require choosing four shifts absent from the public positions,
multiplying the geometry count by 13^4 before language scoring.

Run `python3 experiments/row13_recovery.py` from the repository root.
