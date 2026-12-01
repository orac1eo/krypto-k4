# Controls for crib-based mechanism recovery

Each trial supplies a decoder with a 97-letter ciphertext and the two
authentic K4 plaintext fragments in their published positions. The decoder
searches 44 reading routes, two layer orders, periods 8 and 10, two
alphabets on each side and two signs, for 1,408 labelled models. All
parameters that satisfy the cribs survive. A complete transformation pairs
each plaintext index with its ciphertext destination and a 26-letter
substitution. Two labels describing the same transformation count once.

A unique result requires exactly one transformation and no fitting model
with an undetermined key position. Multiple transformations yield an
ambiguous result. Zero fits means abstention. For a unique result, the
evaluator decrypts the 73 withheld letters and records whether they all
match. The evaluator cannot change the search bounds or break a tie.

## Control samples

The control generator uses seed 314159 and 64 distinct starting positions
from the K3 plaintext. Windows can overlap. It overwrites the two
known-plaintext spans with the authentic K4 fragments. For each resulting
plaintext it constructs four ordinary-alphabet additive ciphers:

1. A direct repeating key of period 8 or 10, alternating between trials.
2. A repeating key of period 11. The 11 shifts are constrained to include
   at least two different values, which suffices for primitive period 11.
3. A plaintext autokey. An eight-letter random primer is followed by the
   plaintext, so the shift at position 9 is the first plaintext letter.
4. A uniform shuffle of the first ciphertext. The 97-letter histogram is
   preserved exactly.

The first condition checks the interface independently of the benchmark's
forward cipher routine. The second and third omit the generating rule from
the catalogue. The fourth checks the response to destroyed positional
structure. All four use the same search, crib values, decision rule and
hidden-letter scoring. Comparisons use paired windows within a trial.

## Results

| Generator | Unique | Ambiguous | No fit | Unique with all 73 hidden letters correct |
| --- | ---: | ---: | ---: | ---: |
| Direct period 8 or 10 | 64 | 0 | 0 | 64 |
| Direct period 11 | 0 | 0 | 64 | 0 |
| Plaintext autokey | 0 | 0 | 64 | 0 |
| Frequency-preserving shuffle | 0 | 0 | 64 | 0 |

Every direct positive has two fitting labels. With the identity route, the
shift-before and shift-after orders are identical on all 97 indices and
on every input letter. Each pair yields a single transformation.

Run `python3 experiments/crib_controls.py` from the repository root. These
counts measure the specified generators on overlapping English carrier
windows. They provide no estimate of the base rate of these ciphers in
historical puzzles or of recovery under arbitrary omitted mechanisms.

### Why exact fits are rare on a random ciphertext

Fix the 24 crib letters, one reading route and one labelled model. Let
*d* be the number of key phases occupied by the cribs. Reveal the
ciphertext at one crib position per occupied phase. Each revealed letter
uniquely determines its phase shift. All 24 − *d* remaining ciphertext
letters are then specified. On independent uniform ciphertext the
probability of an exact fit is 26 to the power *d* − 24. Summing this
over all 1,408 labels gives **8.4949 × 10⁻¹⁸** expected fitting labels
and an upper bound of the same value on the probability of any fit.
Parameter aliases do not affect the validity of this union bound.

A separate bound uses the actual K4 letter inventory. Shuffle its 97
letters uniformly and expose the same *d* representatives first. After
*j* letters have been drawn, at most eight copies of any required letter
remain (K occurs eight times in the inscription). Thus each forced draw
has conditional success probability at most 8/(97 − *j*). Multiply these
bounds for *j* from *d* through 23 and sum over labels. The probability
of **any** exact fit across the whole catalogue is at most
**5.1902 × 10⁻¹²** under this shuffle. The number is rounded upward.

These bounds explain why shuffled controls are easy to reject. A
single-position change outside the cribs can instead preserve the apparent
winning model while corrupting the recovered plaintext. That paired check
is reported by `experiments/crib_benchmark.py`.
