# Running keys tested against the two K4 fragments

We fixed letter order and alignment. The training span was 22–34, the check
span 64–74. Both are public. A holdout prediction here means that fitting
the parameters did not use the second span. The unrestricted two-alphabet
Gromark analysis below uses both spans to characterize the remaining
solutions. [Historical sources and prior work](stage4-sources.md)

## Autonomous affine recurrences

Write the required shift as K = C − P or C + P, using the ordinary or
KRYPTOS alphabet independently on each side. Test a constant bias and a
weighted sum of the previous *r* shifts, all modulo 26. Coefficients,
bias and starting state are free. Differencing entries nine places apart
cancels the bias in the recurrence. At the two renderings of EAST it also
cancels the plaintext contribution to the shift.

With the ordinary ciphertext alphabet the four differences are 1, −1, 1,
−3. An order-two recurrence for these differences would require *u* − *v*
= 1 and *v* − *u* = −3, inconsistent modulo 26. With the KRYPTOS ciphertext
alphabet the differences are 1, 9, 5, 10. Modulo 2 these become 1, 1, 1, 0:
the same input pair would have to produce both outputs. Neither argument
requires a particular plaintext alphabet for the repeated word.

For longer recurrences the first 13 observed shifts fix a training system
of linear equations. At order six, solving separately modulo 2 and modulo
13, then combining the solutions, yields exactly one full parameter set
over the eight conventions. For ordinary plaintext and KRYPTOS ciphertext
with K = C − P, the weights from oldest to newest are (7, 1, 1, 6, 21, 8)
and the bias is 3. Propagating across the gap predicts `TPUZRWMVQQE` at
positions 64–74. All eleven letters disagree with `BERLINCLOCK`.

At order nine, each of the four alphabet pairs admits 64 binary
coefficient/bias vectors on the training span. Neither shift sign changes
the parity test. None of these vectors predicts all eleven held-out
parities. Any lower order embeds in order nine by giving the older
positions zero weight. This excludes orders 1–9 modulo 26 for the stated
alphabet pairs, even if the starting state is chosen at the first crib.
At order ten two binary vectors survive on one pair. Their parity fit
alone does not establish a solution modulo 26.
[Recurrence experiment](../experiments/east_differences.py)

## Plaintext and ciphertext feedback

The autokey experiment tests lags 1–97, unrestricted primers, and the
Vigenère, Beaufort and variant Beaufort rules. Plaintext, ciphertext and
feedback symbols can each use either alphabet. For plaintext feedback,
each anchored chain of positions separated by the lag can be propagated
in both directions; an unanchored chain retains a free symbol. For
ciphertext feedback, everything after the primer is determined directly
from observed ciphertext. [Autokey experiment](../experiments/autokey.py)

A short certificate needs no table convention at all. If encryption is any
fixed function of the current plaintext letter and the previous one, positions
23 and 32 both supply (A, E). Their ciphertexts are L and K. Analogous
repeated inputs exclude lags 2–4 and 42 for this deterministic rule.

Of 2,328 plaintext-feedback labels, 1,153 fit both spans. Exactly one of
these predicts any held-out letter from the first span. It uses ordinary
plaintext and ciphertext alphabets, KRYPTOS feedback and variant Beaufort
at lag 26. The chain from position 22 passes through 48 and predicts K at
74. The other ten held-out letters are unconstrained by training. Across
all 24 labels at this lag, 5,230 of 9,312 ordered position draws from the K4
letter inventory produce some label predicting K at 74. The single hit
offers little discrimination. Ciphertext feedback excludes every lag up to
73; at larger lags both spans lie wholly inside the unrestricted primer.

## Gromark with one or two unknown alphabets

Generate digits by adding the digits four and five positions back modulo
10. We included all 100,000 five-digit primers (including leading zeroes
and the all-zero case), starting with the first letter of K4. A digit
added to a plaintext rank gives the ciphertext rank modulo 26.

| Alphabet freedom | Fit on 22–34 | Fit on both spans |
| --- | ---: | ---: |
| Ordinary plaintext, any ciphertext alphabet | 26 primers | 0 |
| KRYPTOS plaintext, any ciphertext alphabet | 0 | 0 |
| Both alphabets arbitrary | Fitted jointly | 39 primers |

For ordinary plaintext the fitted partial alphabet makes six of the eleven
held-out plaintext letters predictable for every surviving primer. Twenty-four
primers miss all six; the other two get one right apiece. The one-free-alphabet
exclusion replicates prior work. The 39 two-free-alphabet primers reproduce
Bean's published list. We checked all 39 admit complete alphabets.

For a fixed primer each observation gives one equation between a plaintext
letter rank and a ciphertext letter rank. Inside a connected component
these ranks are determined up to a common translation. We reject inconsistent
cycles and repeated ranks on either side, then translate whole components
so that neither alphabet assigns one rank to two different letters.
Unused ranks can be filled arbitrarily. Adding one prospective letter at
one unknown position and rerunning this decision procedure gives the exact
set of possible letters there. [Primer and domain enumeration](../experiments/gromark.py)

| Permitted letters at one unknown position | Number of positions |
| ---: | ---: |
| 26 | 54 |
| 25 | 12 |
| 24 | 6 |
| 23 | 1 |

No unknown letter is fixed. The narrowest domain is at position 86, where
I, N and O are impossible. Positions 47 and 48 each exclude S and T; they
also cannot contain the same letter because their identical ciphertext Zs
receive different digits under every surviving primer. The domains are
marginal: two separately permitted letters need not be possible together.

These tests supply falsifiable constraints for this particular Gromark
variant. They do not identify a unique reading or rank it against English.
For the number of competing decryptions already possible at a *single*
primer, see the [explicit alphabet witness](stage4-sources.md#how-many-readings-can-one-primer-admit).
