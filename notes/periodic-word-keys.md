# Word keys across every minimum-model keystream

Stage 38 leaves eight minimum-dimensional period sets with 33 fitting
alphabet/sign conventions. This follow-up tests every remaining complete
keystream under a frozen component-key rule. Each component key must be
one word of exactly the required length, interpreted in ordinary or
KRYPTOS numerical ranks, with any cyclic rotation. Components may choose
their rank alphabets independently. Word reversal, concatenated phrases
and outcome-selected additions are outside the rule.

The vocabulary consists of all 21,260 words in the existing training-word
fixture plus the four verified PK8 keys METE, METER, METIER and MASTERY.
MASTERY is already present, giving 21,263 distinct words. The rule and
vocabulary were fixed before evaluating these models. Duplicate numerical
keys are removed after alphabet choice and rotation.

| Period set | Fitting conventions | Distinct complete keystreams tested |
| --- | ---: | ---: |
| 7,18 | 1 | 26 |
| 9,16 | 8 | 8 |
| 12,15 | 1 | 26 |
| 5,8,13 | 8 | 8 |
| 6,7,13 | 2 | 52 |
| 7,8,11 | 8 | 8 |
| 7,9,10 | 4 | 8 |
| 7,9,12 | 1 | 26 |
| Total | 33 | 162 |

Each individual convention permits one, two or 26 full 97-position
keystreams. Those cardinalities are computed before testing word keys.
All 162 are enumerated, including cases with unforced plaintext letters.
The catalogue has respectively 22,695; 37,842; 47,936; 51,056; 48,420;
37,080; 25,938; 17,088; 10,296; 2,220; 736; and 36 distinct numerical keys
at lengths 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16 and 18.

There are zero word-key witnesses. In fact, every component of every
keystream has zero catalogue matches even when the other components remain
unrestricted periodic numerical keys. The result therefore excludes more
than the condition that all components be words. Every tested minimum-model
keystream requires all component keys to fall outside this frozen catalogue.

## Removing redundant decompositions exactly

Let D map component key values to all 97 shifts, and let A select the 24
observed shifts. Solve A*k=v over each of the fields modulo 2 and 13.
Map the homogeneous solution space through D and retain a basis of its
image. This removes key transfers that leave the complete keystream
unchanged. Enumerating the remaining image coordinates and combining the
two fields produces exactly the finite keystream spaces listed above.

For each fixed keystream, its component keys form an affine space whose
homogeneous directions are the kernel of D. Project that kernel onto each
component and compute its annihilating linear equations. Hash every
catalogue key by those equations. Matching the particular key's signature
is necessary and sufficient for that component key to extend to a full
numerical decomposition. This handles shared subperiods between keys as
well as constant transfers. If every component had matches, the final
Cartesian check would still require the chosen word keys to reproduce
the same entire keystream jointly.

The experiment constrains the eight minimum models from Stage 38. It does
not exclude the larger fitting period sets, words outside the vocabulary,
phrases, or other ways to derive numerical keys. It neither scores an
unrestricted plaintext for Englishness nor selects a preferred arbitrary
key completion.

Run `python3 experiments/periodic_word_keys.py --save-results data/periodic-word-keys.json`.
The record retains all 33 cases, all 162 complete keystreams and every
component's zero match count. Tests use an independent cyclic-word encoder,
compare the projected join with exhaustive small-catalogue combinations,
check every period-two gauge transfer for a shared-factor example, and
compare distinct binary stream enumeration against exhaustive raw keys.
An independent audit also checked three-component and noncoprime cases.
[Experiment](../experiments/periodic_word_keys.py)
· [All tested streams](../data/periodic-word-keys.json)
· [Tests](../experiments/test_periodic_word_keys.py)
· [Minimum models](periodic-key-sums.md)
