# Kryptos K4

Reproducible experiments on the 97-letter fourth passage of Jim Sanborn's
*Kryptos*. Positions start at 1 throughout the repository. The transcription,
engraved row breaks and known plaintext are in [data/k4.json](data/k4.json).
See the [source notes](notes/sources.md) for provenance.

K4 remains unsolved. The ordinary periodic-key family through length 26 has
been optimized completely within the fixed independent keyword-alphabet
catalogue; its highest-scoring reading is incoherent. The
[closure record](notes/period26-closure.md) includes portable execution
evidence and the limits of that result.

## Stage 1 — What the known plaintext can rule out

The two published fragments contain three Es (positions 22, 31 and 65).
The entire ciphertext contains only two (45 and 93). A transposition preserves
letter counts, so no permutation of the 97 ciphertext letters can yield the
plaintext. The proof covers every reading route through the copper panel.
A substitution combined with a transposition can change the counts.

For substitutions that preserve order, we tested what the fragments imply if
a key advances one step per letter without resetting between the fragments.

| Model | Periods contradicted (out of 97) | Compatible periods with a repeated phase | Periods with no repeated phase among the clues |
| --- | ---: | ---: | ---: |
| Vigenère or Beaufort, ordinary or KRYPTOS alphabet on either side | 49 | 0 | 48 |
| Any fixed permutation of the alphabet per phase | 19 | 30 | 48 |

For the first row, the excluded periods are **1–26 and 30–52**. For both
rows, **27–29 and 53–97** place all 24 known letters in distinct phases.
Each such period lets a repeating additive key fit any two fragments at
these positions. Searching for longer keys solely to fit the clues therefore
cannot distinguish one candidate from another.

The [analysis](notes/periods.md) gives hand-checkable contradictions, a
cross-fragment prediction and the scope of both results. The [CTF survey](notes/ctf.md)
records what can be reused for calibration.

## Stage 2 — What transfers from K3 to K4?

The two K3 worksheets reproduce all 336 ciphertext letters. On K4, using
the same widths with empty cells skipped allows seven checked fits among
3,104 route and substitution configurations. Each passes just one equality.
Among configurations with one equality, a frequency-preserving shuffle gives
an expected 8.02 fits.

Preserving K3's modular structure instead gives 42 anchored permutations
on K4. The best consistent fit passes two equalities. Of 199 shuffled
ciphertexts, 196 do at least as well under the same search.
Allowing an arbitrary single substitution alphabet and all 9,312 cyclic
starts and strides still leaves at least seven of the 24 known positions in
conflict. A single local error cannot reconcile this family with the cribs.
[Worksheet sources](notes/k3-sources.md) · [K1 substitution check](notes/k1-check.md) · [Methods and results](notes/route-transfer.md)

## Stage 3 — Recovery with 24 known letters

Among 176 synthetic problems with a known mechanism, the published K4 clue
positions allowed 140 unique recoveries; all were exact. Each of the other
36 left at least one key phase unseen. One local shift change outside the
clues made every unique return wrong at one letter. On actual K4 none of
the 1,408 short-period configurations fits.
[Known-answer results and PK1](notes/crib-recovery.md) · [Controls](notes/stage3-design.md)

## Stage 4 — What the repeated EAST predicts

The two renderings of EAST exclude a common invertible nine-position change.
Using both public spans excludes autonomous affine shift recurrences through
order nine under the tested alphabets. Ordinary Gromark leaves 26 primers
after the first span and none after the second. Allowing both alphabets to
vary admits 39 primers, but fixes none of the remaining 73 letters. In
that family plaintext positions 47 and 48 must differ.
[Methods and results](notes/running-keys.md) · [Prior work and witness](notes/stage4-sources.md)

## Stage 5 — How much do 39 primers and an English score tell us?

At least 39 two-alphabet Gromark primers also fit 163 of 199 shuffled K4
ciphertexts. With uniform keys, the 24 observations have a likelihood
ratio of 2.003 against independent uniform ciphertext letters. Within this
Gromark family, learning the letter at position 53 would cut 38 distinct
sets of possible plaintexts to at most 19.

Given the correct primer and ciphertext alphabet, a trigram search recovered
five of twelve unedited English passages exactly. With the K4 fragments
inserted at their published positions, it recovered four of twelve. In all
eight misses, swapping two letters absent from the cribs gave a wrong
reading a strictly higher score than the planted text.
[K4 evidence and candidate verification](notes/gromark-evidence.md) ·
[Language controls and performance](notes/language-recovery.md)

## Stage 6 — Can competing mechanisms predict the same unknown letters?

A previous passage used as a running key recovers all 272 letters of
Paradigm's PK5 given its construction and 13 crib letters. Trying K3's
two worksheets and engraved output as running keys yields no matching
K4 columnar route through width 14 under the specified shifts. Two-cube
Trifid at period 23 predicts EA at the start of K4. Its second letter
conflicts with extending the observed crib parity to the whole inscription.
The same parity hypothesis contradicts all 39 crib-compatible Gromark
primers using just six pairs of positions outside the public fragments.
[Week 1 experiments and decision points](notes/week-01.md)

## Stage 7 — Taking the parity rule beyond the clues

None of the 23 crib-compatible forward or inverse two-cube Trifid settings
admits a fixed parity class per plaintext letter over the whole message.
A substitution with two 13-letter rows and a periodic column shift does
admit complete keys. At the shortest fitting period, 16, both column
numberings force NRT at positions 42–44. The six corpus books contain
no NRT in 3,291,160 letter trigrams. The known K3 passage also contains
out-of-corpus trigrams at its X separator. At period 16 the search
recovered 645 of 674 unforced positions across twelve planted English
passages. Fifteen of nineteen matched shuffles of the inscription scored
at least as high as K4 under the same search.
[Joint constraints and predictions](notes/parity-sprint.md) ·
[Evaluation on the hidden parity trace](notes/parity-language.md) ·
[Full-message recovery controls](notes/row13-recovery.md) ·
[The 1989 clock and a 24-sector route](notes/clock-1989.md)

## Stage 8 — Where can the cipher restart?

With one substitution alphabet and a choice of reading each word forwards
or backwards, at most 20 of the 24 public letters can match, even with
every word division free. Ragbaby's word counter also fails for every
possible division and every common alphabet size capable of producing K4.
The two occurrences of ST give a short test even with separate fixed
plaintext and ciphertext rank orders. If the shift increases by the same
amount within each word, one of the two ST pairs must straddle a boundary.

An interrupted additive key can fit at length 22. Only four keys attain
that minimum across the eight rank conventions tested. Across all four
and every compatible restart schedule, position 62 must be F or O.
In a separate model with first-order plaintext and ciphertext feedback,
the E at position 22 must fall inside a word. Each prediction depends on
its mechanism. [Interrupted keys](notes/interrupted-key.md) ·
[Word reversals and anagrams](notes/word-routes.md) ·
[Ragbaby counters](notes/ragbaby.md) · [Feedback](notes/word-feedback.md)

## Stage 9 — Can the entrance Morse determine the key changes?

Fourteen photographed stretches of copper supply 220 visible marks.
Their directly transcribed groups give 258 finite placements that span
both K4 clues in ideal Morse time. Of 196 additive settings fitting
EASTNORTHEAST, every one makes a wrong prediction in BERLINCLOCK. The
Stage 8 feedback model needs seven restarts in two intervals where
standard Morse timing permits at most six.
[Photographs and transcription](notes/morse-sources.md) ·
[Mark counts](notes/morse-resets.md) · [Transmission time](notes/morse-timing.md)

A separate experiment lets dot, dash and silence each select a substitution
table. One window of the Morse encoding of K3 plaintext fits all 24 K4
letters. It fixes 18 other letters, including O at 62. Training on the
first fragment alone predicts no letter of the second at that alignment.
The same search finds a compatible window in 1,487 of 3,996 disjoint
literary passages when each gets the same three K3 layouts. The candidate
also requires unusually high plaintext letter diversity within each state.
[Signal constraints and controls](notes/morse-selectors.md) ·
[Full-reading search](notes/morse-k3-recovery.md) ·
[Likelihood of the 18 forced letters](notes/morse-k3-likelihood.md)

## Stage 10 — Does the Morse hypothesis predict the second fragment?

Classical Fractionated Morse encodes plaintext in groups of three marks
and separators. BERLINCLOCK alone excludes every fixed triplet alphabet.
Across all word divisions and offsets in the forward ciphertext, none of
248,832 placements has the required repetition pattern. EASTNORTHEAST
gives a separate contradiction. Reading the groups by any of the 9,312
cyclic starts and strides still yields no common key for the two fragments
even with their separation left free. [Fractionated Morse and controls](notes/fractionated-morse.md)

Using timed Morse to choose substitution tables gives a different result.
Even after both cribs are fixed, 198,084,782,388 distinct signals survive
with letter and word gaps. A source model that averages over independent
Morse letters and uniform table permutations gives the observed second
ciphertext fragment 0.021–0.025 times its probability under independent
uniform ciphertext, given the first fragment. Averaging over the full K3
plaintext windows gives 0.16. [Exact waveform counts](notes/morse-selector-diversity.md)
· [Predictive likelihood](notes/morse-crib-likelihood.md)

The one K3 window that fits both cribs requires nine, 22 and 21 distinct
plaintext letters in its three states. None of 30,400 overlapping windows
from Sanborn's writing and transcribed speech reaches all three counts
after inserting the public cribs. The sole Stage 9 literary window that
does reach them would require the same table to decrypt O to both I and B.
[Author samples and the conflicting positions](notes/morse-author-controls.md)

## Stage 11 — Does a missing cell survive two worksheet turns?

A skipped key phase on the 97-letter worksheet gives no fit through period
25. Its single period-26 fit passes only one repeated-phase comparison.
On a 98-cell modular worksheet, deleting a ciphertext cell and its linked
plaintext cell gives two complete readings at period 22. Both reproduce
the inscription. Both score below every held-out English control, and 540
of 999 shuffled inscriptions fit by the same period. [Skipped key phase](notes/worksheet-composition.md) · [Two complete readings](notes/missing-route-cell.md) · [Shuffle controls](notes/missing-cell-controls.md)

In a blind test on twelve passages encrypted with a short repeating key,
the 97-cell solver recovered eleven natural passages in full. Changing one
ciphertext letter outside the clues left all twelve with a unique top
reading and none exactly correct. [Blind recovery](notes/worksheet-blind.md)

## Stage 12 — Can blocks or ciphertext feedback explain the clues?

A fixed affine Hill decryption on blocks of two, three or four letters
conflicts with the public plaintext for every block alignment and every
ordinary or KRYPTOS rank alphabet on either side. All 72 settings fail
already modulo two, even when singular matrices are allowed.
[Block equations](notes/hill-cribs.md)

We also let the previous ciphertext letter drive an affine recurrence of
the numerical key. Every recurrence through order seven conflicts with
fully known local windows in the two clues under all eight alphabet and
sign conventions. This extends the search to a key state driven by the
ciphertext. Higher orders require checking whether locally compatible
coefficients propagate across the unknown interval.
[Ciphertext feedback](notes/recurrence-key.md)

## Stage 13 — Can two geared alphabet wheels use an unknown alphabet?

A continuous step plus periodic carry cannot explain K4 with any shared
alphabet permutation. Two self-maps reduce the coefficients, and a connected
21-letter constraint graph excludes noninvertible carry coefficients.
Normalizing the remaining coefficient leaves 4,753 schedules. Every one
has a contradictory cycle or a rank collision. The proof covers every
positive carry interval, including intervals longer than the inscription.
[Finite obstruction](notes/wheel-obstructions.md) · [General search](notes/wheels.md)

A planted benchmark with the correct schedule disclosed shows the remaining
alphabet ambiguity. The first joint completion recovers one of twelve full
passages, although every completion re-encrypts exactly.
[Conditional recovery](notes/wheel-controls.md)

## Stage 14 — Can independent wheel alphabets remove the contradiction?

Giving each side its own arbitrary alphabet still excludes every single
carry schedule. Of 3,213,028 settings after absorbing the constant into
the ciphertext alphabet, 87,408 satisfy the bipartite cycle equations.
Every remaining setting forces two distinct letters on the same side to
share a rank. This extends the exclusion to two independent permutations
and every positive carry interval. [Independent alphabets](notes/independent-wheels.md)

## Stage 15 — What does a second carry counter buy?

Two counters starting at zero admit 2,712 schedules on 36 period pairs.
Every schedule has a pair of complete alphabets and a verified round trip.
With observed alphabet entries fixed, each still permits 13! × 12! alphabet
pairs. Across the schedules, every unknown position admits at least 24
letters, so this family forces no new plaintext letter. Independent counter
phases remain unsearched. [Complete witnesses](notes/two-carry-wheels.md) · [Prediction limits](notes/two-carry-predictions.md)

## Stage 16 — Can language recover the unused alphabet entries?

A fixed-placement pilot searches 226 representatives under unit scaling,
with three restarts and 3,000 proposals each. Its best score is −229.892,
and its ten saved readings all reproduce the ciphertext. Four planted
controls recover 251 of 292 hidden letters when true clue ranks are given,
and 85 when the first feasible packing is fixed. Neither arm recovers a
complete passage. These failures limit what the K4 score can establish.
[Search and keys](notes/two-carry-search.md) · [Recovery controls](notes/two-carry-controls.md)

## Stage 17 — Can moving observed components improve recovery?

The optimizer now translates whole observed components in both alphabets,
preserving the clues and bijections. At the same 2,034,000-proposal budget,
K4's best score improves to −228.423, with an incoherent full reading.
Four planted controls recover 93/292 hidden letters at the original budget
and 104/292 at ten times that budget. None is fully recovered.
[Search](notes/two-carry-component-search.md) · [Controls](notes/two-carry-component-controls.md)

## Stage 18 — Is the true layout reachable?

Exact enumeration finds 185, 408, 2,785 and 28,001 legal normalized
placements in the four planted cases. Every placement graph is connected.
The first packing reaches the true packing in 2, 3, 9 and 6 moves.
Unobserved-letter swaps connect the completions within each placement,
so disconnected key spaces cannot explain these four recovery failures.
The result establishes reachability, without a bound on annealing time.
[Connectivity proof and enumeration](notes/component-connectivity.md)

## Stage 19 — Does the score prefer the true text?

Three incorrect planted readings score above the true text under the
trigram objective, even with correct observed ranks supplied. Exact
optimization of that objective cannot recover those truths. A fixed
fourgram model trained on the same independent books ranks all eight
saved incorrect readings below their truths. This repairs a development
comparison, with recovery under the revised score still to be measured.
[Score audit](notes/two-carry-score-validity.md) · [Fourgram model](notes/fourgram-model.md)

## Stage 20 — Does fourgram optimization recover planted messages?

With correct observed ranks supplied, direct fourgram optimization recovers
five of twelve full passages and 817/876 hidden letters. Starting from the
first feasible packing recovers none and 220/876 hidden letters. Four wrong
readings still score above truth, including three among the eight
other-author samples. Longer context improves recovery while leaving both
placement and objective errors. [Twelve-plant recovery](notes/fourgram-recovery.md)

## Stage 21 — How many layouts do the leading K4 schedules allow?

The ten saved Stage 17 schedules each have a connected observed-layout
graph, with 392–1,170 legal normalized placements. Five saved optimized
layouts equal their first placement, four are one move away and one is
two moves away. These exact sets make independent placement enumeration
practical for the selected schedules. [K4 layout graphs](notes/k4-component-connectivity.md)

## Stage 22 — Does screening every placement retain the answer?

All 6,291 placements of the selected ten K4 schedules receive a short
fourgram search, and sixteen finalists receive refinement. The best score
is −216.132, with an incoherent reading. Matching planted trials expose
three outcomes. One recovers completely. One loses its true placement at
screen rank 235. The first other-author trial retains its true placement
at rank one among 24,531, yet returns a five-letter error preferred by the
score. [K4 search](notes/placement-search.md) · [Recovery and failure cases](notes/placement-recovery.md)

## Stage 23 — Can native search remove the screening cutoff?

A C++ kernel runs fixed-placement fourgram annealing while Python verifies
every returned score, crib and ciphertext. A matched 90,000-proposal job
took 0.248 seconds through the native wrapper versus 4.901 seconds in
Python, excluding a separately measured 3.509-second compilation.
Different random generators produce different trajectories. Giving every
placement a full budget recovers the first plant and ranks the second
plant's true placement second, with recovery still incomplete.
[Kernel and timing](notes/native-wheel-search.md) · [Full-budget controls](notes/native-placement-recovery.md)

## Stage 24 — Can lexical context rank the saved errors correctly?

A stationary word model sums unknown segmentations and censored boundary
words, with a fixed geometric escape distribution for unseen spellings.
Trained on the same independent books, it ranks all nineteen incorrect
saved fourgram readings below their truths, with five exact readings tied.
This is a retrospective diagnostic. Independent finite-token enumeration
and normalization tests verify the probability calculation.
[Model and mathematical controls](notes/lexical-model.md)

## Stage 25 — Does a larger budget retain the true reading?

Every placement in two development plants receives ten times the native
budget. One recovers completely. The other reaches 71/73 hidden letters,
but its fourgram winner still beats truth by interchanging two letters.
Lexical scoring prefers truth, yet truth is absent from the candidate set containing one winner
per placement. Candidate retention limits what reranking can
recover. [Budget and retention experiment](notes/native-placement-deeper.md)

## Stage 26 — What happens across every feasible anchored schedule?

All 226 unit representatives and 140,388 legal placements receive three
native restarts of 3,000 proposals each. The 1,263,492,000 proposals produce
140,370 distinct readings. The best fourgram score is −206.031 and the best
lexical score is −278.323397. Both leading settings were outside the earlier
ten, and both readings remain incoherent. Checkpoint replay independently
reproduces the complete result digest and both top-twenty lists.
[Scope, provenance and results](notes/native-k4-search.md)

## Stage 27 — Can a complete swap neighborhood restore discarded truth?

Expanding every retained development reading by all legal single swaps
produces 25,153 and 65,207 distinct candidates. Lexical ranking recovers
both full texts, including the truth absent from the earlier retained set.
The experiment is motivated by a known development error and exhausts
the same generic move set for every parent. [Neighborhood recovery](notes/lexical-neighbors.md)

## Stage 28 — What does direct lexical optimization recover?

Complete-neighborhood lexical ascent recovers the other-author placement
finalist in three moves. Across twelve disclosed-rank diagnostics it
recovers nine full passages, up from five. Two failures remain below truth
and one single-letter error scores slightly above truth. Independent
50- and 80-digit arithmetic confirms that small ranking error.
[Refinement and numerical audit](notes/lexical-refinement.md)

## Stage 29 — validation on new passages

Nine disjoint passages test the unchanged search with the correct schedule
and observed ranks supplied. Lexical refinement recovers seven completely,
while separating one scoring failure from one optimization failure.
[Validation and limitations](notes/lexical-validation.md)

## Stage 30 — adjacent-word probabilities

A stationary word-bigram model sums all segmentations and incomplete edge
words. Independent enumeration checks its probabilities. Retrospective
comparisons reduce two wrong-text margins without reversing them.
[Model and diagnostics](notes/bigram-lexical-model.md)

## Stage 31 — Keyword wheel constraints

An exact join excludes all 77,744 catalogue plaintext alphabets for the anchored two-carry schedules, even with an arbitrary ciphertext alphabet. Independent planted and exhaustive small cases validate the joins.
[Research record](notes/keyword-wheels.md)

## Stage 32 — Lexical refinement of K4 finalists

All forty saved K4 finalists reach single-swap local optima under the fixed word model. Scores improve, but every endpoint remains incoherent. Full keys, trajectories and re-encryption checks are retained.
[Research record](notes/k4-lexical-refinement.md)

## Stage 33 — Earlier clock origins

Origins 0, 336 and 771 cover the K4 start, preceding K3 letters and preceding panel cells. Every positive carry period is represented finitely; all three origins reject the keyword plaintext catalogue.
[Research record](notes/origin-wheels.md)

## Stage 34 — All independent carry phases

All positive periods and independent phases reduce to 2,401 full carry vectors. The exact join rejects the fixed keyword catalogue across 541,416,850 cycle-consistent labels. Independent field elimination confirms the ordinary and KRYPTOS alphabet exclusions.
[Research record](notes/phased-keyword-wheels.md)

## Stage 35 — Worksheet routes and phased clocks

Both orders of the 42- and 14-column worksheet turns, before or after substitution, reject all positive two-carry periods and phases for ordinary or KRYPTOS plaintext ranks. The ciphertext alphabet remains unrestricted.
[Research record](notes/worksheet-phased-wheels.md)

## Stage 36 — A rotor under moving coordinates

An arbitrary rotor permutation is constrained by partial-bijection consistency. All 6,492,304 tested linear-plus-carry schedules conflict with the public letters, covering every positive carry period and phase within this single-rotor model.
[Research record](notes/rotor-conjugation.md)

## Stage 37 — Verified late CTF constructions

Published PK8, PK9 and PK10 constructions reproduce both directions exactly against the official ciphertexts. Pinned fixtures establish periodic-key addition, spiral transposition and a 21-layer composition as concrete experimental mechanisms, without asserting a connection to the K4 algorithm.
[Research record](notes/ctf-late-solutions.md)

## Stage 38 — Periodic sums and a short contradiction

The PK8 periods 4, 5, 6 and 7 imply an integer identity predicting position 69 from the first public fragment. All eight alphabet/sign conventions contradict its known N. Broader period sets are classified by exact keystream-image dimension rather than raw key length.
[Research record](notes/periodic-key-sums.md)

## Stage 39 — Word keys in minimum periodic models

All 162 remaining keystreams in the eight minimum-dimensional period sets are enumerated exactly. Every component fails the frozen rotated-word catalogue even with unrestricted companion keys. Kernel projection preserves all equivalent decompositions.
[Research record](notes/periodic-word-keys.md)

## Stage 40 — Spirals and periodic substitutions

All 2,341 declared ragged spiral routes reject the four PK8 periods on either side of the route. Single periods through 21 also fail; longer-period fits have weak predictions and include saturated models. A research assessment separates these exclusions from unsuccessful heuristic searches.
[Research record](notes/spiral-periodic-keys.md) · [Research assessment](notes/research-review-40.md)

## Stage 41 — Word keys across all declared period sets

All 1,216 fitting pair and triple conventions fail the frozen rotated-word key rule. Exact projections reject most cases; nine remaining triples require 5,250 indexed queries and yield no witnesses. Empty vocabulary lengths are distinguished from numerical contradictions.
[Research record](notes/all-periodic-word-keys.md)

## Stage 42 — Periodic keys on both sides of a route

Two independently keyed substitutions separated by three specified routes fail in all 384 bounded settings. EASTNORTHEAST alone supplies every contradiction. Literal composition controls and independently reconstructed certificates verify the two coordinate systems.
[Research record](notes/interleaved-periodic-keys.md)

## Stage 43 — Reusable exact field elimination

Factoring each constraint matrix once accelerates the declared layered benchmark by 17.44 times. The full optimized scan reproduces every saved summary and survivor field. Exhaustive small-field audits validate consistency and prediction; this stage changes cost, not cryptanalytic coverage.
[Research record](notes/field-factorization.md)

## Stage 44 — Phase graphs across all spiral routes

Exact graph constraints reject all 299,648 short-period two-sided settings across the spiral catalogue. Two cases require joint second-fragment constraints despite unrestricted individual letters. Independent field comparisons and integer cycle certificates verify the exclusion.
[Research record](notes/spiral-phase-graph.md)

## Stage 45 — Nonlinear conversion between periodic layers

An explicit A-Z/KRYPTOS conversion between keyed layers creates permutation constraints on key slots. Exhausting all 26 roots per connected component rejects every one of 768 declared settings, with no additive gauge assumption. Opposite-variable elimination independently reproduces the counts.
[Research record](notes/mixed-alphabet-layers.md)

## Stage 46 — Mixed alphabet layers across all spirals

The unchanged permutation-constraint solver rejects all 599,296 settings across the full spiral catalogue. Disconnected components are counted exactly. An independent opposite-elimination audit agrees on 8,192 fixed sample settings; the complete outcome stream has a reproducible digest.
[Research record](notes/mixed-spiral-layers.md)

## Stage 47 — Unknown column order after a spiral

Every eight-column order is tested after the fixed PK9-style spiral. The period-nine primary arm and four two-sided extensions yield no joint fits across 1,612,800 settings. A conditional control uniquely recovers the actual PK9 column order and full 144-letter plaintext.
[Research record](notes/keyed-spiral-periodic.md)

## Stage 48 — Period sensitivity of the keyed spiral

All periods 1–25 fail within the fixed spiral and unknown eight-column-order construction. Period 26 leaves 11,520 weak fits, each imposing one repeated-phase equality and admitting 17,576 completions. Every conditional key and plaintext mask is retained; no plaintext recovery is claimed.
[Research record](notes/keyed-spiral-periods.md)

## Stage 49 — Exact completion of the remaining keys

All 202,475,520 completions of the period-26 survivors are scored under the frozen fourgram objective. Every retained winner is independently rescored and re-encrypted. The best K4 reading remains incoherent; conditional controls recover 12 of 12 supplied-route texts.
[Research record](notes/keyed-spiral-completions.md)

## Stage 50 — Photographic checks of Antipodes

Conservative photographic readings support 97 upper-copy and 43 lower-copy letters; 54 lower positions remain unknown. Independent visual review corrected unsupported crop prefixes. No observed letter differs from the reference, and boundary spacing does not justify changing the ciphertext.
[Research record](notes/antipodes-collation.md)

## Stage 51 — Recovery with column order withheld

All three newly selected disjoint passages are recovered exactly with column order, numerical key and outer convention withheld. The search exhausts 696,009,600 completions under the frozen objective. Architecture and period remain supplied; the weekly checkpoint records this limitation and the unsolved K4 objective.
[Research record](notes/keyed-spiral-discovery.md) · [Week 1 checkpoint](notes/week-01-review.md)

## Stage 52 — Published Kryptos language as recovery controls

Six fixed K2/K3 windows recover exactly with column order, key and convention withheld, while preserving source spellings. The frozen pipeline enumerates 1,151,579,520 completions. These published-text controls test language applicability within the supplied architecture, not historical cipher discovery.
[Research record](notes/kryptos-discovery-controls.md)

## Stage 53 — Hill blocks before unknown column order

All 322,560 linear and affine Hill settings fail the joint clue equations before invertibility is considered. Exact row-space invertibility checks and independent literal controls validate the solver. The exclusion retains the specified 96-letter block alignment and rank-preserving singleton rule.
[Research record](notes/hill-keyed-spiral.md)

## Stage 54 — Independent keyword alphabets and periodic keys

An exact signature join covers both 77,744-alphabet catalogues without expanding their Cartesian product. Only periods 24 and 26 survive; all matching groups, counts and membership digests are retained. No plaintext ranking is claimed for these remaining spaces.
[Research record](notes/periodic-keyword-alphabets.md)

## Stage 55 — Exact period-24 completion by dynamic programming

All 576 period-24 alphabet pairs receive exact optima under the frozen fourgram objective. The dynamic program represents 6,843,672,576 completions and retains deterministic ties. All outputs and reversal symmetries pass independent checks; the best reading remains incoherent.
[Research record](notes/period24-keyword-completion.md)

## Stage 56 — A short obstruction to permutation keys

Positions 28 and 66 both map R to P, forcing equal shifts in distinct period-26 slots. This excludes every full permutation key under any two fixed alphabets without enumerating catalogue pairs. General periodic keys remain unaffected.
[Research record](notes/permutation-periodic-key.md)

## Stage 57 — Admissible bounds for a period-26 pilot

A frozen 100,000-pair prefix pilot prunes only 256 parents with independent-window bounds. The remaining parents are completed exactly, but the full period-26 family is not searched. Measured cost motivates stronger bounds and broader fixed sampling before expansion.
[Research record](notes/period26-bound-pilot.md)

## Stage 58 — A shared-variable bound for period-26 completion

A fixed sample of 1,072 alphabet pairs tests a bound that preserves shared key variables. Against the same verified incumbent, it prunes 1,045 pairs versus two for independent windows. Every sampled optimum is checked by the separate exact engine. The sample produces no better reading; full-census coverage and parallel throughput remain unmeasured.
[Research record](notes/period26-shared-bound.md)

## Stage 59 — Checkpointed parallel ranges for period-26 completion

A six-worker pilot covers six disjoint ranges totaling 6,144 labels. Serial and parallel decisions agree: 6,005 labels are pruned and 139 completed exactly. Atomic checkpoints, verified resume, range coverage and global tie handling pass independent checks. Measured speedup is 3.34 times; no full-family scan was launched.
[Research record](notes/period26-range-pilot.md)

## Stage 60 — An exact periodic-key boundary for arbitrary alphabets

For two arbitrary fixed rank alphabets, exactly eight key lengths at most 26 fit the public observations: 8, 13, 16, 19, 20, 23, 24 and 26. Eighteen exclusions have directly checkable rank-collision certificates; the remaining lengths have complete constructive witnesses. Four new exclusions use only four observations each. A distinct-entry period-19 witness separates architectural feasibility from keyword-catalogue restrictions.
[Research record](notes/arbitrary-periodic-alphabets.md)

## Stage 61 — A certified reversal quotient and production plan

Simultaneous alphabet reversal partitions all 265,330,418 period-26 labels into 132,665,209 exact two-label orbits. A dense representative index preserves original tie order. A 6,144-label pilot agrees with the original engine; six contiguous production ranges, 100,000-label checkpoints and an eight-hour execution deadline are frozen. The artifact records preparation and pilot coverage, not a completed full search.
[Research record](notes/period26-canonical-production.md)

## Stage 62 — An exact common-alphabet Beaufort boundary and completion

Common-alphabet Beaufort fits the public observations only at key lengths 23 and 26 through 26. The frozen keyword catalogue has no length-23 survivors and 1,270 length-26 alphabet labels. Exact optimization covers all 22,321,520 numerical key completions; the highest-scoring reading is incoherent. Certificates, constructive witnesses and every catalogue optimum are retained.
[Research record](notes/common-beaufort.md)

## Stage 63 — Recovery with both keyword alphabets withheld

Six new held-out passages are recovered in full with both alphabets and all key values withheld, using frozen nested catalogues of 16, 64 and 128 labels. Exact searches cover 20,010 compatible parents and 351,695,760 key labels, including a control admitting every candidate pair. The experiment measures recovery within these restricted catalogues; it does not establish discovery over the full catalogue or identify the K4 architecture.
[Research record](notes/keyword-alphabet-discovery.md)

## Stage 64 — An exact boundary for progressive periodic primers

A primer plus a fixed shift per cycle has 402 feasible and 274 certified impossible length/drift settings among 676 labels. Unit scaling reduces construction to 104 cases, with every expanded outcome checked directly. The minimum feasible primer has five entries; this is not a repeating period-five cipher. Arbitrary alphabet witnesses establish compatibility only, without a language search or claims about hidden K4 letters.
[Research record](notes/progressive-periodic-alphabets.md)

## Stage 65 — A cheaper unary bound before shared-variable completion

Three fixed unary relaxations provide another safe bound on all 1,072 Stage 58 sample parents. Paired complete-cascade benchmarks measure a 1.20-fold scan speedup under the original seed and 5.98-fold under a stronger verified seed, with separate process timings and scope limits. Literal positive and signed-weight controls pass. The ongoing production run is unchanged; any future handoff must preserve old prefixes and seed provenance.
[Research record](notes/period26-unary-bound.md)

## Stage 66 — Preserving old prefixes when changing the bound engine

A separate controller preserves byte-identical Stage 61 prefixes and assigns only their remaining tails to the audited unary-bound engine. The bounded pilot covers 192 old labels plus 576 new labels, with independent engine agreement. Snapshot locks, immutable provenance, global seed verification and exact union checks are validated. No production interruption or full-coverage claim is part of the pilot artifact.
[Research record](notes/period26-tail-handoff.md)

## Stage 67 — A complete length-five progressive catalogue census

All 26 drifts at primer length five have zero matching independent alphabet pairs in the frozen 77,744-alphabet catalogue. The timing gate stopped the proposed lengths 1–18 expansion; the artifact explicitly retains this partial scope. Full-catalogue planted controls and an independent adjacent-phase-signature audit verify the length-five result.
[Research record](notes/progressive-catalogue.md)

## Stage 68 — A complete short progressive-primer catalogue census

One shared-input native process completes all 468 length/drift settings for primer lengths 1–18. Lengths 1–16 have no catalogue pairs; length 17 has 12 labelled parents and length 18 has 276. An independent adjacent-phase-signature audit verifies every count and membership hash. These survivors contain 7,188 complete numerical keys; census witnesses are not language-search results.
[Research record](notes/progressive-catalogue-batch.md)

## Stage 69 — Comparing published search scopes

A pinned-source audit of two public repositories distinguishes their large single-variable dictionary scans from independent keyword-alphabet pairs. Their retained compatible settings are not inconsistency proofs. Sixteen source-file hashes, the exact role restrictions and a re-encrypted scope witness support the comparison; no external search code was executed.
[Research record](notes/public-search-scope.md)

## Stage 70 — Exact completion of all short progressive catalogue survivors

All 7,188 complete keys from the length-17 and length-18 census survivors are enumerated without alias reduction. Independent verification covers every parent, key, full reading, re-encryption and frozen fourgram score. The 3,594 distinct readings each have a reversal mate; the highest-scoring reading remains incoherent. This completes the finite short-primer search, without establishing the intended K4 architecture.
[Research record](notes/progressive-completions.md)

## Stage 71 — Exact closure of the ordinary periodic catalogue search

The complete period-26 search covers 132,665,209 reversal representatives and all 265,330,418 original parent labels. Its frozen fourgram maximum is −224005, with an incoherent reading. Together with the prior census and length-24 completion, this closes ordinary key lengths 1–26 within the fixed independent-alphabet catalogue. A portable archive retains all 1,332 chunks and supports compiler-free verification.
[Research record](notes/period26-closure.md)

## Stage 72 — Exact counts for longer progressive primers

The complete 208-row census covers primer lengths 19–26 and every drift. Lengths 19–22 have no catalogue pairs; lengths 23–26 retain explicit counts and membership hashes. Independent verification reproduces every row and the drift-zero census. Drifts separated by 13 share clue-compatible memberships in this layout, but are not treated as equivalent full readings.
[Research record](notes/progressive-long-catalogue.md)

## Stage 73 — Exact completion of length-23 progressive primers

All 80 length-23 catalogue parents are optimized exactly over six free primer values, covering 24,713,262,080 implicit keys. Every result is checked under the original progressive equation; independent optimization and two separate Python factor-DP checks agree. The highest score is −235934 and its reading is incoherent. Conditional recovery controls pass, without claiming blind alphabet discovery.
[Research record](notes/progressive23-completion.md)

## Stage 74 — A measured parallel pilot for progressive length 24

A fixed 192-parent sample gives identical exact optima, keys, ties and work counts in serial and six-worker execution. Measured wall times are 26.64 and 5.21 seconds. Independent checks reproduce all results and the complete parent ordering. The full 15,224-parent run remains separate from this performance pilot.
[Research record](notes/progressive24-pilot.md)

## Stage 75 — Durable execution of the complete progressive length-24 family

A bounded interruption/resume pilot validates immutable result chunks, verified orphan adoption, exact coverage and independent rescoring. The audited plan assigns all 15,224 parents to six workers in 32-parent chunks, with a fifteen-minute execution budget. Full production is a separate prepared invocation, and every parent optimum is retained.
[Research record](notes/progressive24-run.md)

## Stage 76 — Separately routed alphabet coordinates

Five capacity certificates exclude the fixed column routes for arbitrary input and output rectangles and every row permutation. This covers a 2-by-13 coordinate split without enumerating alphabets; it does not exclude arbitrary column routes.
[Research record](notes/coordinate-split.md)

## Reproduce

From the repository root, use Python 3.8 or later. Native experiments also
require `g++` with C++17 support. Their tests skip when the compiler is absent.

```sh
python3 experiments/periods.py
python3 experiments/substitution.py
python3 experiments/substitution.py --period 8
python3 experiments/k3.py
python3 experiments/route_transfer.py
python3 experiments/substitution_routes.py
python3 experiments/modular_routes.py --shuffles 199
python3 experiments/pk1_recovery.py
python3 experiments/crib_benchmark.py
python3 experiments/crib_controls.py
python3 experiments/crib_coverage.py
python3 experiments/east_differences.py
python3 experiments/autokey.py
python3 experiments/gromark.py
python3 experiments/gromark_match.py
python3 experiments/primer_controls.py
python3 experiments/check_reading.py --controls
python3 experiments/language_controls.py
python3 experiments/gromark_search.py
python3 experiments/column_running_key.py
python3 experiments/column_order.py
python3 experiments/fractionation.py
python3 experiments/keyed_cube.py
python3 experiments/material_clue.py
python3 experiments/worksheet_keyword.py
python3 experiments/primer_parity.py
python3 experiments/parity_transfer.py
python3 experiments/parity_language.py
python3 experiments/row13_recovery.py
python3 experiments/clock_turns.py
python3 experiments/interrupted_key.py
python3 experiments/word_routes.py
python3 experiments/ragbaby.py
python3 experiments/word_feedback.py
python3 experiments/morse_resets.py
python3 experiments/morse_timing.py
python3 experiments/morse_selectors.py
python3 experiments/morse_k3_recovery.py
python3 experiments/morse_k3_likelihood.py
python3 experiments/fractionated_morse.py --routes
python3 experiments/morse_crib_likelihood.py
python3 experiments/morse_selector_diversity.py
python3 experiments/morse_author_controls.py
python3 experiments/worksheet_composition.py
python3 experiments/worksheet_blind.py
python3 experiments/missing_route_cell.py
python3 experiments/missing_cell_controls.py --earliest
python3 experiments/hill_cribs.py
python3 experiments/recurrence_key.py
python3 experiments/wheels.py
python3 experiments/wheel_obstructions.py
python3 experiments/wheel_controls.py
python3 experiments/independent_wheels.py
python3 experiments/two_carry_wheels.py
python3 experiments/two_carry_predictions.py
python3 experiments/two_carry_search.py
python3 experiments/two_carry_controls.py
python3 experiments/two_carry_component_search.py
python3 experiments/two_carry_component_controls.py
python3 experiments/component_connectivity.py
python3 experiments/fourgram_model.py
python3 experiments/fourgram_recovery.py
python3 experiments/k4_component_connectivity.py
python3 experiments/placement_search.py
python3 experiments/placement_recovery.py
python3 experiments/native_placement_recovery.py
python3 experiments/lexical_model.py
python3 experiments/native_placement_deeper.py
python3 experiments/native_k4_search.py
python3 experiments/lexical_neighbors.py
python3 experiments/lexical_refinement.py
python3 experiments/lexical_precision.py
python3 experiments/lexical_validation.py
python3 experiments/bigram_lexical_model.py
python3 experiments/keyword_wheels.py
python3 experiments/k4_lexical_refinement.py
python3 experiments/origin_wheels.py
python3 experiments/phased_keyword_wheels.py
python3 experiments/phased_alphabet_audit.py
python3 experiments/worksheet_phased_wheels.py
python3 experiments/rotor_conjugation.py
python3 experiments/ctf_late_solutions.py
python3 experiments/periodic_key_sums.py
python3 experiments/periodic_word_keys.py
python3 experiments/spiral_periodic_keys.py
python3 experiments/all_periodic_word_keys.py
python3 experiments/interleaved_periodic_keys.py
python3 experiments/spiral_periodic_fast.py
python3 experiments/spiral_phase_graph.py
python3 experiments/mixed_alphabet_layers.py
python3 experiments/mixed_spiral_layers.py
python3 experiments/keyed_spiral_periodic.py
python3 experiments/keyed_spiral_periods.py
python3 experiments/keyed_spiral_completions.py
python3 experiments/antipodes_collation.py
python3 experiments/keyed_spiral_discovery.py
python3 experiments/kryptos_discovery_controls.py
python3 experiments/hill_keyed_spiral.py
python3 experiments/periodic_keyword_alphabets.py
python3 experiments/period24_keyword_completion.py
python3 experiments/permutation_periodic_key.py
python3 experiments/period26_bound.py
python3 experiments/period26_shared_bound.py
python3 experiments/period26_ranges.py
python3 experiments/arbitrary_periodic_alphabets.py
python3 experiments/period26_canonical.py prepare --directory /tmp/k4-stage61-plan
python3 experiments/common_beaufort.py
python3 experiments/keyword_alphabet_discovery.py
python3 experiments/progressive_periodic_alphabets.py
python3 experiments/period26_unary_bound.py
python3 experiments/period26_tail.py pilot --directory /tmp/k4-stage66-new-pilot
python3 experiments/progressive_catalogue.py
python3 experiments/progressive_catalogue_batch.py
python3 experiments/progressive_completions.py
python3 experiments/period26_closure.py verify --directory data/period26-closure
python3 experiments/progressive_long_catalogue.py
python3 experiments/progressive23_completion.py
python3 experiments/progressive24_pilot.py
python3 experiments/progressive24_run.py prepare --directory /tmp/k4-stage75-plan
python3 experiments/coordinate_split.py
python3 -m unittest discover -s experiments
```
