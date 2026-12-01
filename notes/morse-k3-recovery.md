# A timed K3 passage as a selector for K4

Encode the [336-letter K3 plaintext](../data/k3.json) in International
Morse. Each dot occupies one time unit and each dash three. Leave one
silent unit between marks and three between letters. Each K4 ciphertext
letter uses one of three independent substitution alphabets selected by
dot, dash or silence. The 3,011-unit tape supplies 5,830 placements of a
97-unit window across both directions. Exactly one placement admits all
24 published plaintext letters. It runs backwards from forward unit 868
to 772, counting from 1. These are parts of K3 letters 92 and 82,
respectively, in the passage about removing the doorway.

On that schedule, the first thirteen letters fix no individual letter in
the second fragment. All eleven state-and-ciphertext pairs in the latter
are new to the tables. The validation fragment can still rule out a
placement when distinct slots demand the same plaintext letter.

## Consequences that require no language score

The combined cribs fix 18 more positions. A question mark below permits
multiple letters. The model fixes several relationships between these
positions, since two occurrences of the same ciphertext symbol under the
same state must decrypt identically.

```
???S???????????A?E???EASTNORTHEAST?I?NO??NST?K?L??N?????????BO?BERLINCLOCK??????N?????K??????K??T
```

* The three letters immediately before BERLINCLOCK must be BO followed
  by an unspecified letter. This excludes the literal extension THEBERLINCLOCK.
* The corrected ciphertext parity at positions 16, 38, 48, 61 and 87
  conflicts with the observed class of the forced plaintext letter there.
  For example, the known A at 23 has even corrected parity and the A
  forced at 16 has odd corrected parity. This placement cannot coexist
  with a [global parity rule](parity-sprint.md).
* The dot table uses four further distinct ciphertext symbols, the dash
  table thirteen and the silence table eleven. Their respective pools of
  unused plaintext labels have sizes 21, 17 and 16. The product of the
  three falling factorials gives **371,168,419,527,303,830,175,744,000,000**
  distinct full readings consistent with this placement and both cribs.

A bijection preserves the number of distinct symbols within each state.
A K4 plaintext would therefore need the following three inventories.

| State | Positions | Distinct plaintext letters required |
| --- | ---: | ---: |
| Dot | 12 | 9 |
| Dash | 39 | 22 |
| Silence | 46 | 21 |

Insert the public cribs at their K4 positions in every 97-letter window
of the three Stage 5 held-out books. Of 1,343,117 windows, 24 have a total
of at least 52 distinct letters summed separately across the three states.
Only one reaches or exceeds all three counts individually, and its counts
are exactly 9, 22 and 21 (Edgeworth, zero-based offset 605,392 in the
normalized text). This comparison uses neither key optimization
nor a particular English scoring rule. The windows overlap and share
three authors. It measures how unusual such a distribution is in these
texts. [Corpus and preprocessing](language-data.md)

As a sculpture-specific comparison, insert the same cribs in all 240
overlapping windows of the solved K3 plaintext. None reaches even the
combined count of 52. K3 supplied the candidate schedule, so this
comparison reuses the source. [K3 transcription](../data/k3.json)

## Can a search recover the letters?

We fit the unfixed table entries by exchanging two plaintext labels within
one state. Each search starts from random permutation completions, climbs
to a local maximum and restarts. Each trial has 120,000 swap evaluations.
The score sums the Stage 5 trigram log probabilities over the 75 trigrams
touching at least one hidden letter. The solver checks the full score and
re-encrypts its output after the search.

For twelve held-out passages we inserted the same 24 plaintext letters
and enciphered the result with the same schedule. The planted tables fix
the same crib-site ciphertext as K4, preserving the unique surviving
placement. The optimizer recovered 237 of 376 unforced letters and zero
whole passages. In all twelve trials, the returned text scored above the
true reading. Scores ranged from −179.724 to −159.716. On K4 the best
reading obtained scored −230.780. This gives a fully invertible example.
The rows map ciphertext A–Z to plaintext in order.

```
dot       PFKSUENYCJALHDQRWZTIXMVOGB
dash      KAMJFOXQYIGHCBPRNSDVZTUWEL
silence   FDUXJWEYVGKABHRCOTSNILMZQP
plaintext RAGSIRZPXQIHADRAVEDDMEASTNORTHEASTRIMNODINSTJKPLUKNIGHISVFMYBODBERLINCLOCKMXJGPONGUJYXKZQZFXJKUPT
```

A second comparison kept the 24 K4 crib-site letters and shuffled the
remaining ciphertext separately inside each of the three states. This
preserves the state-wise inventories and all three sets of table entries
fixed by the cribs. None of the first 19 shuffles scored as high as K4. We extended the same
fixed-seed series to 199 shuffles after seeing the initial result. Twelve
matched or exceeded K4, with scores ranging from −260.920 to −214.465.
This modest rank and the unusually diverse alphabets leave the placement
as a conditional prediction without a convincing full reading.

Run `python3 experiments/morse_k3_recovery.py` to reproduce the exact
mask, optimized keys, planted trials and first 19 matched controls. Use
`--shuffles 199` for the extended control and `--corpus gutenberg.zip`
for the inventory comparison. [Experiment](../experiments/morse_k3_recovery.py) ·
[Exhaustive small controls](../experiments/test_morse_k3_recovery.py)
