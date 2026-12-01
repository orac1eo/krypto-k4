# Ragbaby with the word divisions removed

No division of K4 into words lets a Ragbaby counter and a single mixed
alphabet produce both public fragments. The alphabet may contain extra
symbols, and its order, the starting word number and the position within
that word are all free. The American Cryptogram Association describes
24-, 26- and 36-symbol alphabets. The result covers every alphabet size
that could emit all 26 distinct symbols on the sculpture.
[ACA specification and worked example](https://www.cryptogram.org/downloads/aca.info/ciphers/Ragbaby.pdf) ·
[K4 transcription and clue positions](../data/k4.json)

Let `r` give each symbol its distinct rank on a circle of size `N`. At
the first letter of word `w`, add `w` to the plaintext rank. Advance the
shift by one for each subsequent letter in the same word. For a word
starting at 1 and a letter at offset 0, this gives

    r(ciphertext) = r(plaintext) + w + offset  (mod N).

Reversing the common alphabet covers subtraction of the same counter.
Any constant step coprime to `N` is also covered, since multiplying every
rank by its modular inverse reduces it to step one. The test assumes that
word starts advance the word number by one, ciphertext letters keep their
positions, and the same rank function applies on both sides.

## Contradictions visible in the inscription

With the conventional first word numbered 1, the shift at position 33 is
at most 33. At a word boundary it resets to the next word number, and
between boundaries it increases one step per letter. At position 33, S
encrypts to itself, so its positive shift must equal a multiple of `N`.
This already excludes the conventional 36-symbol case. With 26 symbols
the shift there must equal 26. The other self-map, K at 74, and the
repeated mapping from R to P at 28 and 66 constrain the suffix.

There is also a small consequence that survives separate plaintext and
ciphertext alphabets. Positions 24–25 and 33–34 both read ST. If each
pair were inside a word, both ciphertext rank differences would equal
the plaintext rank difference from S to T plus one. The ciphertext pairs
are RV and SS. The first difference is nonzero and the second is zero.
Consequently a cut after position 24 or 33 is necessary even if each word
can start at an arbitrary shift. This implication alone leaves many
boundaries available.

## Updating the output alphabet inside a word

Allow each word its own arbitrary starting substitution. After each letter
apply the same permutation `H` to that substitution's outputs. Suppose only
that the runs NORTHEAST (26–34) and CLOCK (70–74) are each uninterrupted.
Either may begin or end inside a longer word. Two occurrences of the same
plaintext letter, `k` positions apart in a run, must have ciphertexts
related by `H^k`. The two Ts give `H^5(R) = S` and the two Cs give
`H^3(M) = P`.

Try `H(x) = ax + d mod 26` with any invertible `a` and any `d`. In
ordinary alphabet order, none of the 312 updates satisfies both equations.
In KRYPTOS order the sole survivor is `(a, d) = (19, 7)`. Its iterates
give R → K → A → D → I → S and M → E → B → P. It also maps Q to N
in three steps. At 27 and 30 those ciphertexts encode O and H. A
one-to-one starting substitution cannot assign the same initial output
to two different letters. Thus both rank conventions fail under the
uninterrupted-run assumption. The script checks every pair in each run.

## Enumeration at fixed alphabet sizes

At each known position, an observed letter pair and its proposed shift
give an edge between two symbol ranks. Within a connected component,
summing the shifts assigns relative ranks. Reject a contradictory cycle
or two distinct symbols forced into one rank. Rotate the remaining
components to find disjoint placements on the circle. Every such
placement extends to a full alphabet.

| Alphabet size | State at position 22 | First-fragment fits | Joined candidates | Shared-rank fits |
| ---: | --- | ---: | ---: | ---: |
| 26 | Reachable from word 1 at position 1 | 138 | 51,489 | 0 |
| 36 | Reachable from word 1 at position 1 | 0 | 0 | 0 |
| 26 | Arbitrary word and offset residues | 276 | 66,377 | 0 |
| 36 | Arbitrary word and offset residues | 336 | 9,695 | 0 |

The first count includes different initial states with the same internal
word divisions. At size 26 with the conventional start the 138 schedules
have 120 distinct internal patterns. The joined count pairs a first fit,
an attainable counter state at 64, and a suffix through 74. Equivalent
ways to cross the gap are counted once per end state. Here the prefix
and suffix each pass their own relative-rank tests, and R to P has the
same shift in both fragments. All joins still fail when the components
must assign the same ranks to shared symbols.

## An unbounded alphabet

Two integer constraint formulations allow `N` itself to be an unknown
with the single lower bound `N >= 26`. Each observed symbol gets a
distinct integer rank in `[0, N)`. Subtracting any common rotation of
the ranks preserves the equations, so one symbol can have rank zero.
Only symbols present in a crib pair need explicit ranks. Any partial
injection extends to all 26 letters. At position 22, the word number
and shift independently take any residue. Their difference represents
the within-word offset, including the case where K4 began mid-word.

The first formulation introduces a Boolean after every letter from
position 22 through 73. A boundary advances the word number by one and
sets the next shift to that new number. Otherwise the word number stays
fixed and the shift increases by one. Both counters wrap at `N`. The sum
of two residues is below `2N`, so encryption requires the plaintext rank
plus the shift to equal the ciphertext rank or that rank plus `N`.

The second formulation keeps unwrapped integer counters and jumps directly
between observed positions. Suppose the gap takes `g` steps, the incoming
word is `w`, and the incoming shift is `s`. With no cut the next state
is `(w, s+g)`. With `b` cuts the next word is `w+b` and its shift can
be any integer from `w+b` through `w+g`. Every value is attainable:
reserve the specified final prefix, then distribute the remaining steps
among the `b` cuts. The unknown 29 letters between positions 34 and 64
therefore require a gap of 30 steps.

At position `i`, either unwrapped counter is at most `N-1+i-22`.
The plaintext rank plus shift minus ciphertext rank exceeds `-N` and
is at most `2N-2+i-22`. The multiple of `N` in that difference thus
has an integer coefficient from zero through at most
`1 + ceil((i-22)/26)`. Enumerating those coefficients keeps every
equation linear in the unbounded size. The two formulations both return
UNSAT on K4 using Z3 5.4.1. No dictionary, plaintext score or assumed
reading at any hidden position enters either check.

## Reproduction

Run `python3 experiments/ragbaby.py` for the fixed-size enumerations,
the ACA example and planted two-fragment controls at sizes 26 and 36.
The regression tests also compare relative-rank fitting against every
four-letter permutation and gap summaries against explicit boundaries.
With the optional `z3-solver` package installed, add `--smt` for both
symbolic-size checks and planted ciphertexts at sizes 26 and 43. Those
plants use shuffled alphabets, irregular word lengths, a continued word
counter and a first crib that starts inside a word. Add
`--archive gutenberg.zip` for a separate word-length control. None of
761,202 word-aligned 97-letter windows in the six pinned books gives
the standard size-26 zero shift at position 33. That count depends on
the chosen corpus and tokenization. The exact exclusions do not.
[Solver](../experiments/ragbaby.py) · [Tests](../experiments/test_ragbaby.py) ·
[Corpus and archive digest](language-data.md)
