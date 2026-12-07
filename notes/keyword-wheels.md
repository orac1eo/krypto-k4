# Keyword alphabets for the two-carry wheel family

The unrestricted two-carry model admits thousands of settings and large
alphabet spaces. This experiment tests a concrete keying procedure. Take
the distinct letters of a keyword in their original order, then append
unused letters from either the ordinary or KRYPTOS alphabet. Include both
the resulting alphabet and its complete reversal. Plaintext and ciphertext
may independently choose any alphabet in the catalogue.

The keyword list contains all 21,260 words in the fixed training-word
fixture, plus the empty keyword and KRYPTOS, PALIMPSEST, ABSCISSA, BERLIN,
CLOCK, BERLINCLOCK, EAST, NORTH and EASTNORTHEAST. After duplicate keywords
are removed there are 21,266 entries. The construction yields 77,744
distinct alphabets. Word frequency imposes no cutoff.

Every one of the 2,712 labelled surviving schedules is tested, with a free
additive constant c modulo 26. The schedules use anchored carry periods
1 ≤ q ≤ r ≤ 97 and arbitrary coefficients a, b and d modulo 26. The
previous cycle and injectivity exclusions remain necessary for any keyword
alphabet. Unit-scaled schedules are retained separately, since scaling
alphabet ranks can leave the keyword family.

For two crib positions with the same ciphertext letter, the cipher rank
and constant cancel. The required difference of plaintext ranks is the
negative difference of the scheduled shifts. There are ten such comparisons
across the 24 crib letters. Hashing these vectors allows every plaintext
alphabet to be joined against every surviving schedule without enumerating
all alphabet pairs.

The first join produces zero matches. Thus none of the 77,744 plaintext
alphabets can realize a surviving schedule, even if the ciphertext alphabet
is left arbitrary. The implementation also supplies the second join for
cases that survive. It derives the required ranks of the 14 observed cipher
letters, normalizes them against the first observed cipher rank, and joins
against normalized catalogue ciphertext ranks. The difference at the
reference letter recovers c. Any result is checked against every crib
and full ciphertext reproduction.

The catalogue has 74,210 distinct first-join vectors and 65,008 distinct
normalized ciphertext vectors. Both joins return zero results. The tested
schedule, alphabet-pair and constant labels represent 426,183,661,842,432
configurations. This count describes logical coverage; the implementation
uses hashing and algebraic exclusions instead of evaluating that many
complete encryptions.

The result narrows this particular wheel construction. It does not exclude
keywords outside the fixed list, arbitrary phrases, differently ordered
alphabet tails, carry offsets, or other methods of deriving an alphabet.
The catalogue is an explicit testable keying hypothesis, with no claim
that the sculpture establishes this procedure.

Run `python3 experiments/keyword_wheels.py`. A planted test uses distinct
keyword alphabets, a reversed plaintext alphabet and constant 17. An
independent literal counter encoder supplies its ciphertext. A second test
compares both joins against exhaustive alphabet-pair and constant search
on a small catalogue.
[Experiment](../experiments/keyword_wheels.py)
· [Tests](../experiments/test_keyword_wheels.py)
· [Fixed vocabulary](../data/english-words.json)
· [Unrestricted wheel family](two-carry-wheels.md)
