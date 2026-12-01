# Can the E at position 22 start a feedback cipher word?

In the following first-order feedback model it cannot. The B at position
64 can start a word. The distinction follows from the 24 published
letters without assigning any English word boundaries.

Let a word's first letter pass through a fixed permutation S. For every
subsequent letter use a second fixed permutation T and add a correction
from the previous plaintext and ciphertext letters. In ciphertext ranks,

    C[i] = T(P[i]) + b * rank(P[i-1]) + c * C[i-1]  (mod 26).

The ciphertext rank order and the order for the previous plaintext letter
can each be ordinary or KRYPTOS. Both coefficients range from 0 through
25. The resulting 2,704 labelled settings each allow every choice of the
two permutations. Word lengths and both ends of each crib are free unless
explicitly fixed. Position 1 starts a word.

## Why the boundaries can be tested

For each pair of consecutive known letters, subtract the two feedback
terms from the observed ciphertext rank. If this site lies inside a word,
the remainder must be the image of the current plaintext letter under T.
Two sites whose plaintext letters agree and remainders differ, or vice
versa, cannot both be interiors. At least one must start a word. Conversely,
two starts must agree on their observed images under S whenever they agree
on the input, and distinct inputs must have distinct images.

These pairwise conditions suffice for completing the two tables on the
observations tested. A partial injection of a finite alphabet extends to
a permutation. The solver branches on the endpoints of each unsatisfied
interior conflict, seeking the fewest starts compatible with the start
table. The first letter of a crib has an unknown predecessor. We omit its
equation unless it is required to be a start. This relaxation preserves
any impossibility and gives lower bounds on the number of inside-crib
starts. A complete witness below establishes that the lowest bound is sharp.

| Assumptions on starts | Settings passing the local test |
| --- | ---: |
| E at 22 starts a word | 0 |
| B at 64 starts a word | 163 |
| Both open | 217 |
| Both open, every one-letter word is A, I or O | 24 |
| Both open, short words drawn from the vocabulary below | 0 |

Across the 217 settings, at least seven of the **22 positions with known
plaintext predecessors** must start words. Even restarting at every engraved
row would put only one start there, at position 67. A complete set of
parameters attains seven. In ordinary rank order take b = 6 and c = 25.
The images of A through Z under S and T are respectively
`ANMBGCDEWHIVJQFKLPOSRTUXYZ` and `SBODFEHUAJNZKQGLMPCIRTVWXY`.
Start words at positions 1, 21, 26, 28, 31, 34, 64, 67, 70 and 72.
Decryption fits both public fragments and re-encryption reproduces the
whole inscription. The same construction proves feasibility with a start
at 64. It gives no independent evidence for its key.

For the vocabulary check, allow any word of length six or more. For
shorter words allow A, I, O, the clue words EAST, NORTH and CLOCK, and
every two- to five-letter token in the three Stage 5 training books.
Tokens are maximal runs of ASCII letters. Only substrings within a known
fragment can affect the test. For any two proposed starts inside that
fragment, the intervening letters must split into permitted words, even
if additional starts are inserted. This necessary condition already
rejects every setting. Abbreviations, names or vocabulary absent from the
books could change this result. [Texts and normalization](language-data.md)

## Controls

Twelve planted ciphertexts span both rank orders independently and use
different substitutions and boundaries. The generating coefficients and
the two planted starts are accepted on all twelve. A separate small-instance
test enumerates every division of each of 120 fixtures, builds the tables
explicitly and compares the exact minimum with the graph solver.

Of 99 shuffles of the 24 crib-site ciphertext symbols, 85 admitted a
local fit starting at 22. The remaining fourteen also ruled out this
start. This fixed-seed comparison measures how often the local check finds
a contradiction under that shuffle.

Run `python3 experiments/word_feedback.py --shuffles 99`. The optional
`--corpus gutenberg.zip` rebuilds the short-word set from the pinned
archive and checks it against the fixture. [Experiment](../experiments/word_feedback.py)
