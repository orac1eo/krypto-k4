# Word keys across all fitting periodic pairs and triples

Stage 39 tested only the smallest fitting periodic-sum models. This
extension covers every pair of distinct periods from 2 through 26 and
every triple from 2 through 13, under all eight rank/sign conventions.
The rotated-word rule is unchanged: one exact-length training or PK8 word
per component, any cyclic rotation, and independent ordinary or KRYPTOS
numerical ranks. It admits 320,657 distinct numerical keys across the
specified lengths. No vocabulary or phase rule was selected from outcomes.

The 520 period sets give 4,160 labelled conventions. Of these, 949 pair
conventions and 267 triple conventions fit both public fragments with
unrestricted numerical keys. The remaining 2,944 conventions already
conflict with the linear equations. All 1,216 fitting cases were processed;
there was no computational truncation.

| Family | Unrestricted joint fits | Empty catalogue at a required length | Individual word-key projection fails | Cases reaching the joint hash join | Word-key witnesses |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pairs | 949 | 739 | 210 | 0 | 0 |
| Triples | 267 | 0 | 258 | 9 | 0 |

The vocabulary contains no words of length 19 or 21 through 26. These empty
lengths account for the 739 pair rejections in the first column of tests.
Those 739 cases remain consistent numerical-key models. Their rejection
here follows solely from the chosen vocabulary lacking a required length.
Individual projections eliminate another 210 pair cases and 258 triple
cases. The nine remaining cases are one convention at periods 10,11,13
and all eight conventions at 11,12,13. They require only 5,250 hash queries
and produce zero compatible projected key pairs.

## Exact component projection and joint compatibility

For each convention, solve the full 24-letter crib system over fields 2
and 13. Its affine key space includes every numerical periodic-key
assignment that fits the observations. Project its homogeneous directions
onto a component and compute annihilating equations. A word key's signature
under those equations determines whether it extends to some assignment of
the other numerical keys. Catalogue indices are reused across conventions
with the same period set. The most selective estimated projection is
checked first, which changes evaluation order without changing coverage.

For a surviving triple, eliminate the component with the shortest period.
At observations sharing one of its phases, the differences of the other
two components must equal the observed shift differences. Hash the first
component's word keys by this difference vector and query with the required
vector minus the second component's vector. Each matching pair then fixes
the eliminated component at its observed phases, allowing an exact lookup
of compatible word keys. The two-component case uses the same phase lookup
after subtracting one proposed key.

No Cartesian product of the word catalogues is materialized. Only matching
hash buckets would require joint verification. Every resulting key tuple
would be checked against all observations and full ciphertext reproduction.
The exhaustive result is zero tuples, with every rejection retained in the
record. A null component count denotes a component skipped after another
component had already proved that case impossible.

The full run took approximately 38.77 seconds with peak resident memory
107,904 KiB. The preflight catalogue used approximately 88 MiB. These timings
describe this implementation and machine. The exact coverage applies to
the frozen word rule and declared period sets. Longer period combinations,
additional components, different vocabularies and non-word keys remain
outside the experiment.

Run `python3 experiments/all_periodic_word_keys.py --save-results data/all-periodic-word-keys.json`.
Tests compare both pair and triple joins with exhaustive small-catalogue
searches, including shared factors and incompletely observed phases. A
separate exhaustive binary-key test checks the individual projections.
[Experiment](../experiments/all_periodic_word_keys.py)
· [All fitting cases and rejections](../data/all-periodic-word-keys.json)
· [Tests](../experiments/test_all_periodic_word_keys.py)
· [Frozen word rule](periodic-word-keys.md)
