# Published Kryptos plaintext as discovery controls

## Source review and frozen Stage52 scope

Use six nonoverlapping 97-letter windows: zero-based offsets 0, 97 and
194 in corrected K2, then the same offsets in K3. Seeds are 52013 through
52018 in that order. The windows are chosen by position before scoring;
no spelling corrections, separator removal, padding or window replacement
is permitted. K1 is too short for a 97-letter case and is not padded.

K2 is the corrected 370-letter reading from the Kryptos Group's recipient
account dated 19 April 2006. Retain UNDERGRUUND and all literal X letters,
including the corrected ending XLAYERTWO. Strip punctuation and spaces,
uppercase, and retain only ASCII letters. The freshly retrieved source
page has SHA256
`e06f061ef6a8b8988694dd9fe51ebfc6ce0e81628008df214b47f60395d52bcb`,
matching the repository's earlier source record. Its normalized plaintext
hash is `cb5420f5cd5e8def287353d8522a79bb066a76c083746d56f4fed85e23a5a165`,
also matching the previously pinned Morse control. Independently decrypt
the page's engraved ciphertext transcription with KRYPTOS/ABSCISSA after
inserting the missing S before its final eight letters: the result agrees
exactly with the corrected paragraph. This distinguishes the recipient's
reported correction from our reproducible numerical check.
[Correction account](https://www.elonka.com/kryptos/CorrectedK2Announcement.html)

K3 is the existing 336-letter fixture, retaining DESPARATLY, X at position
318 and terminal Q, and excluding the following question mark. Its text
hash is `ea07f4ff5bc4ffcf6cd2a3e33263d25543ea81d1089ed9a413021d75db46aafc`.
The existing worksheet encoder independently reproduces all 336 ciphertext
letters. The fixture records its plaintext source and ciphertext source.
[K3 source review](k3-sources.md) · [Fixture](../data/k3.json)

Both texts are published and have already been used in this repository's
Morse and style diagnostics. K3 also supplied route and running-key ideas.
They are not unseen validation texts. Neither is included in the frozen
fourgram training corpus (Emma, Father Brown and Moby-Dick). This experiment
changes neither training data nor scoring. It tests whether this fixed
pipeline recovers text with the spelling and character conventions of
the solved inscriptions, under a new synthetic encryption mechanism.

Supply the Stage51 architecture, widths and period 26, but withhold each
planted column order, numerical key and outer convention. For each case,
search all 8! orders and eight conventions, then enumerate all 26^3
completions of every compatible parent. Use seed 52013+trial for the
shuffled order and numerical key; convention is trial modulo eight.
Only plaintext positions 22–34 and 64–74 are given to the solver. Preserve
all outcomes, top 100, true-parent optimum and parent-winner digests. The
expected six-case runtime is a few minutes. Failure is recorded without
altering the objective or selecting an alternative passage.

The selected windows cover the first 291 normalized letters of each
source. They therefore include UNDERGRUUND and DESPARATLY, but not K2's
corrected ending or K3's terminal X/Q. Those endings are retained and
verified in the full source fixture for provenance; they are not silently
claimed as scored control content. The source tails are deliberately
omitted by the prespecified nonoverlapping-window rule.

## Verification and reproduction

Two focused tests pass. They independently decrypt the corrected K2
ciphertext, verify its pinned plaintext hash and exact irregular spelling,
reproduce K3's ciphertext through the historical worksheets, verify every
window against its unedited source interval, and compare all six synthetic
ciphertexts with the independent literal spiral/grid encoder.

The fitting stage receives only ciphertext and the 24 selected plaintext
letters. Reference order and key are used afterwards to check that the
correct affine key space was retained. Every returned parent winner and
global top-100 candidate is independently rescored and re-encrypted by the
unchanged Stage49 wrapper. The artifact retains the global lists, the
true-parent optimum and reproducible digests over all parent winners;
the digest format is the same as Stage51.

```
python3 experiments/kryptos_discovery_controls.py --k2-page /tmp/k4-corrected-k2.html --save-results data/kryptos-discovery-controls.json
python3 -m unittest discover -s experiments -p test_kryptos_discovery_controls.py
```

The first command's source path must contain the reviewed correction page
bytes. Omit `--k2-page` to use the checked-in source/window fixture.

## Results

All six published-text windows are recovered exactly, including all 73
withheld letters in each case. The reference text is the unique highest
scoring labelled completion in every search. No parent optimum outscores
truth. All scores use the original frozen fourgram table.

| Source window | Fitting parents | Enumerated completions | Truth / optimum score | Next score | Seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| K2, offset 0 | 11,520 | 202,475,520 | −140,009 | −153,896 | 28.33 |
| K2, offset 97 | 3,600 | 63,273,600 | −170,064 | −185,397 | 11.41 |
| K2, offset 194 | 11,520 | 202,475,520 | −185,817 | −198,924 | 29.18 |
| K3, offset 0 | 15,120 | 265,749,120 | −152,853 | −168,405 | 36.79 |
| K3, offset 97 | 11,520 | 202,475,520 | −158,398 | −166,566 | 28.79 |
| K3, offset 194 | 12,240 | 215,130,240 | −136,467 | −149,856 | 29.66 |

The six searches cover 1,151,579,520 setting-specific completions and take
164.16 seconds in total, including candidate fitting and independent
verification. The count does not assert global plaintext uniqueness
across settings. Per-case score separation establishes a unique optimum
within each declared labelled search space.

These controls support the fixed pipeline's ability to recover the
selected published Kryptos language, including its irregular spellings,
when encrypted using this particular synthetic architecture. They do not
recover the historical K2/K3 encryption without supplied architecture,
and they do not prove that Stage49's highest-scoring K4 candidate is a
solution or that no English solution exists in its tested family. Six
known-text controls cannot supply a population success probability.

[Source and window fixture](../data/kryptos-discovery-windows.json)
· [Full results](../data/kryptos-discovery-controls.json)
