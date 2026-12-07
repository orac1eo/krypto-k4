# Screening every placement within ten selected wheel schedules

The component-move searches rarely moved far enough from their initial
alphabet placement. We therefore enumerated every legal placement for each
of the ten schedules saved by the Stage 17 trigram search, fixing the
largest observed component at rank zero to remove the common rotation.
The selection of those ten schedules remains inherited from that earlier
heuristic search.

Their legal placement counts are 410, 392, 569, 544, 393, 526, 614, 1,010,
663 and 1,170, in the saved schedule order. All 6,291 placements were
screened with the fixed fourgram model. At each placement the unobserved
letters were initially completed alphabetically, then randomized for one
restart of 400 swap proposals. The seed is 22013 + 100000*s + p, where s
is the zero-based schedule index and p indexes lexicographically sorted
legal placement tuples.

The highest-scoring sixteen placement results across all ten schedules
were refined with three restarts of 10,000 proposals each. The first
restart retained its screened free-letter assignment. The other two
randomized those letters. This guarantees that a refinement retains or
improves its input score. Refinement seeds are 22013000 + j in descending
screen-score order, with stable ties. The total budget is 2,996,400 swap
proposals, of which 2,516,400 belong to screening.

The procedure exhausts legal observed-component placements within the
selected ten schedules. Its finite search over unused alphabet letters
provides no optimality bound. It also leaves the other 216 unit-representative
schedules outside this run. Every retained result is checked against the
public fragments and all 97 ciphertext letters.

Run `python3 experiments/placement_search.py` to reproduce the search.
[Placement screening and refinement](../experiments/placement_search.py)

## K4 result

The highest refined fourgram score is −216.132. It uses periods 12 and 13,
coefficients (2,7,11), and normalized component offsets (11,22,14,13).
The corresponding screen score was −226.844. Its complete reading is

```
TIJZRIJYVIVOAXXONMINDEASTNORTHEASTTHEVDDURINGVAPOLOGAOGVCXDHJXBBERLINCLOCKEDHIMWKYVRGCXCJXOEJLJXO
```

The text remains incoherent. Complete alphabets, placement indices, seeds,
screen scores and refined scores for the ten best results are stored in
[the result file](../data/placement-search.json). An additional verification
recomputed every saved fourgram score, re-encrypted each full reading, and
reconstructed each recorded component placement from its alphabet pair.

## What the screening can miss

In the matching conditional experiment, the true schedule was supplied for
two Carroll samples. The true placement ranked fourth of 185 for trial 0,
which was subsequently recovered in full. For trial 1 it ranked 235th of
408 and was eliminated before refinement. The returned reading recovered
38 of 73 hidden letters. Enumerating the placements therefore removes one
source of incompleteness while the finite screening budget can still discard
the true placement. A poor result under this procedure cannot rule out a
schedule or the two-counter family.
[Conditional recovery trials](placement-recovery.md)
