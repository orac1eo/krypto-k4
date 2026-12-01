# Can a keyword alphabet realize the period-14 worksheet fit?

K1 and K2 begin their common alphabet with KRYPTOS and append all unused
letters in A–Z order. For K4, allow *any* such prefix with up to seven
distinct letters, any 14-letter additive key, and at most one omitted
worksheet cell. The plaintext and ciphertext use the same alphabet.
**None of these alphabets fits the 24 public letter pairs.** An
unrestricted alphabet does admit a fit under these conditions.
[K1 working convention](k1-check.md) ·
[Omission model and unrestricted witness](material-clue.md)

There are 3,315,312,000 distinct candidate alphabets. Every shorter
prefix is covered by extending it with letters already at the start
of its alphabetically sorted tail until the prefix has length seven.
Choosing the seven *members* first gives only 657,800 sets.
For each set the 19 unselected letters have known ranks from 7 to 25.

If two observations share a phase, their ciphertext rank minus plaintext
rank must agree modulo 26. The [one-omission test](material-clue.md)
rules out all placements except cuts before positions 33, 34, 64, 65,
66 and 67. Here each cut stands for a change of phase between adjacent
observations. All six require the same seven rank equations. In this
table, two adjacent letters mean the sum of their ranks modulo 26.

| Sum | Equal sum |
| --- | --- |
| AP | CK |
| CR | MT |
| EF | GO |
| HZ | LN |
| IQ | OT |
| LQ | NV |
| NP | RT |

For example, N at 26 and L at 67 require the same shift under all six
cuts. The ciphertexts are Q and V, so `r(Q) − r(N) = r(V) − r(L)`.
For each prefix set, the search first checks equations involving only
tail letters. It then assigns distinct ranks 0 to 6 to prefix members
as needed and rejects a branch as soon as an equation disagrees. Any
prefix letters absent from the equations may fill the unused ranks
in any order. Summing over every set yields zero completions even for
these seven necessary equations alone.

A positive control enciphers the K4 cribs with the actual KRYPTOS
alphabet, a period-14 key and one skipped cell before position 64. The
search retains an ordering of the planted prefix. A separate
seven-symbol fixture compares the counting procedure to all 210
ordered three-letter prefixes by direct permutation.

## Whole-message parity check on the unrestricted witness

Patrick observed that, within the two public fragments, each plaintext
letter has a consistent parity for ordinary ciphertext index (A = 0)
plus position. Impose that same rule provisionally on all 97 positions.
The unrestricted period-14 witness in the omission experiment reads
J at positions 1 and 40 for all 26 choices of its unconstrained key
letter. At the first position O has index 14, and at the second S has
index 18. Adding the respective zero-based positions gives 14 and 57,
opposite parities. This disproves whole-message consistency for these
26 readings. Whether the rule extends beyond the public fragments
remains unknown. [Patrick's observation and search history](https://www.kryptosbot.com/crib-parity)

Run `python3 experiments/worksheet_keyword.py` to regenerate the equations,
search the keyword alphabets and check the readings.
[Experiment](../experiments/worksheet_keyword.py)
