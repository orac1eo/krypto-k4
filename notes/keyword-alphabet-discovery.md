# Recovery with both keyword alphabets withheld

Stage 63 tests whether the fixed fourgram objective can recover planted
97-letter messages while both rank alphabets and all numerical key values
are withheld. It uses the direct period-26 architecture from Stage 54,
with nested catalogues of 16, 64 and 128 alphabet labels. All six new
passages are recovered exactly at every catalogue size, including all
73 letters outside the supplied observations.

These are finite recovery controls. They do not establish recovery across
the full 77,744-label catalogue or identify the architecture of K4.

## Frozen design

The [plan](../data/keyword-alphabet-discovery-plan.json) and
[passage fixture](../data/keyword-alphabet-discovery-windows.json) were
written before any search. Their SHA-256 digests are

```
plan:    759355448538b2ba4b16d39d5462218a324851b57d123a35e9c2b1c1ee3ed145
windows: b0fcf371b028fdfc2270b48c008b6cd47ca991d3673f3970687995c2c3986257
```

The catalogue generator starts from the exact Stage 54 catalogue. It sorts
its reversal-orbit representatives lexicographically, samples 64 orbits
with seed 63001, and orders the two labels within each orbit by their
original catalogue ID. The first 8, 32 and 64 orbits form the three nested
catalogues. The plan retains every alphabet, recipe and original ID.
Both reversal labels remain in every search.

Select two passages per held-out author at offsets
floor((normalized_length−97)×j/32), j = 3, 5, in the pinned Gutenberg
archive. Normalization omits the first line, uppercases and retains ASCII
A–Z. Before encryption, the generator verifies archive identity and rejects
any overlap with the Stage 19, 29 or 51 windows or with another new window.
Carroll, Edgeworth and Whitman remain disjoint from the three authors used
to train the frozen fourgram model. The new offsets were not selected by
plaintext content or search outcome.

For each passage, seeds 63013 through 63018 select two independent alphabet
labels uniformly from the smallest 16-label catalogue, allowing equality,
and 26 independent numerical key values. The period-26 additive rule
produces the ciphertext. The solver receives that ciphertext, the natural
plaintext letters at positions 22–34 and 64–74, the architecture and the
128-label catalogue. It receives neither alphabet identity, numerical key,
remaining plaintext nor a truth-derived score threshold. The plaintext
fragments are not replaced by K4's words.

Selecting the true alphabets from the smallest catalogue ensures that all
three searches contain truth. The nested comparison measures the effect
of adding distractors around these fixed plants; it is not a random sample
of true alphabet pairs from each larger catalogue.

## Complete search and evaluation

The fitting function accepts only ciphertext, observations and candidate
alphabets. It enumerates every compatible pair in the 128×128 Cartesian
product and recovers the observed phase values. The only free key phases
are 8, 9 and 10, counting from zero. Every parent is completed exactly over
26^3 assignments by the existing Stage 55 engine. Batches of 512 bound
memory usage; no score cutoff, screening or planted incumbent is used.

Each returned reading independently reproduces the ciphertext, public
letters and frozen Python fourgram score. The smaller-catalogue winners
are then selected from the same complete collection of parent optima.
Only after search does evaluation consult the planted text, alphabet IDs
and key. It reports the true-parent optimum, hidden-letter accuracy,
truth score gap, retained winning labels and readings, and the number of
parent optima scoring above truth.

That last count is a count of parent maxima, not truth's exact rank among
all key completions. Likewise, the saved best wrong parent optimum is not
necessarily the best wrong completion: a parent whose optimum is truth
may have an unsaved second-best wrong reading. The engine retains one
lexicographically preferred optimum per parent, so the experiment does not
enumerate every tied completion or certify uniqueness of the full text.

## Results

| Passage | Compatible parents at 16 / 64 / 128 labels | Truth score | Hidden letters recovered |
| --- | --- | ---: | --- |
| Carroll, offset 10,082 | 12 / 208 / 804 | −149199 | 73/73 at all sizes |
| Carroll, offset 16,804 | 12 / 174 / 766 | −152606 | 73/73 at all sizes |
| Edgeworth, offset 65,006 | 256 / 4,096 / 16,384 | −150486 | 73/73 at all sizes |
| Edgeworth, offset 108,343 | 16 / 206 / 812 | −137721 | 73/73 at all sizes |
| Whitman, offset 50,828 | 4 / 68 / 338 | −187387 | 73/73 at all sizes |
| Whitman, offset 84,713 | 8 / 148 / 906 | −163194 | 73/73 at all sizes |

The six largest-catalogue searches contain **20,010 compatible parents**
and **351,695,760** implicit complete key labels. The smaller searches are
nested subsets, so their counts are not added again. Native optimization
took **58.910 seconds**; total preparation, optimization and verification
took **87.574 seconds** in this run.

The first Edgeworth passage has E at both positions 22 and 74, the only
repeated key phase in this observation layout. Encryption therefore gives
the same ciphertext letter at both positions. Their phase equation is
identically satisfied for every alphabet pair, leaving all 16,384 parents
compatible. This case was retained as prescribed and still recovers all
97 letters.

Every true-parent optimum equals truth. Every nested search returns two
winning parent labels related by simultaneous alphabet reversal and one
retained winning reading, equal to truth. No retained parent optimum
scores above truth. Increasing catalogue size raises the best wrong-parent
score in several cases, but does not change any selected reading. These
six outcomes show no recovery failure under the prescribed distractor
expansion; they do not measure a general failure probability or rule out
objective misspecification in other texts or larger catalogues.

The earlier Stage 55 completion controls supplied the true alphabets.
Here both alphabets are discovered within a declared finite catalogue.
Stage 51 withheld a column order in a different architecture. These controls
therefore address a distinct uncertainty, while still supplying the direct
periodic model, key length and restricted alphabet family.

## Reproduction

The checked-in fixtures suffice for the search:

```
python3 experiments/keyword_alphabet_discovery.py --save-results data/keyword-alphabet-discovery.json
python3 -m unittest discover -s experiments -p test_keyword_alphabet_discovery.py
```

A C++17 compiler is needed for native completion. Tests of saved artifacts
need only the Python standard library. The `--prepare ARCHIVE` option
creates a fresh frozen plan and passages and deliberately refuses to
overwrite existing fixtures. `make_plan()` and `build_windows()` can be
called to compare regenerated values with the retained fixtures without
changing them.

Three tests regenerate the frozen catalogue, verify interval disjointness,
independently reconstruct all plants, compare parent coverage with a
literal repeated-phase check, and re-encrypt and rescore every saved parent
optimum. They also independently select the nested winners and check the
reported hidden-letter accuracies and parent-maxima counts. The artifact
retains every parent optimum rather than only a shortlist.

[Experiment](../experiments/keyword_alphabet_discovery.py)
· [Tests](../experiments/test_keyword_alphabet_discovery.py)
· [All results](../data/keyword-alphabet-discovery.json)
