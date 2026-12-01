# Period bounds from the two K4 cribs

The observations are aligned triples of position, plaintext and ciphertext.
Period *p* means the encryption rule repeats every *p* positions. A key of
length *p* may itself have a smaller period. Starting phase is arbitrary:
rotating all phase numbers leaves these tests unchanged. Row resets, skipped
letters, transpositions and irregular key schedules are outside the model.

## Fixed alphabets and a periodic shift

Number letters from 0 to 25. On the plaintext and ciphertext sides,
independently choose either the ordinary alphabet or KRYPTOS followed by the
unused letters in alphabetical order. A known plaintext letter fixes the
required shift: K = C − P for Vigenère, or K = C + P for Beaufort, modulo 26.
Variant Beaufort negates the Vigenère shifts, preserving every equality.
This gives eight distinct tests of shift equality.

For each period from 1 through 97, compare shifts at all known positions
that share a phase. One disagreement excludes that period. All eight tests
give the same result: periods 1–26 and 30–52 fail. At every other period
the cribs occupy 24 different phases. For any such period *p*, exactly
26^(*p* − 24) length-*p* key vectors fit the observations under each fixed
choice of alphabets and formula.

For ordinary Vigenère at period 13, positions 22–34 alone determine a full
cycle. In phase order starting at position 1, the key reads
`CYYGCKAZBLZCD`. It decrypts positions 64–74 to `LVNXVNKPFQJ`,
missing all eleven letters of `BERLINCLOCK`. This is a cross-check using
public clues, not a blind discovery.

The untested periods follow from the layout of the clues themselves.
Within either fragment the possible positive separations cover 1–12.
Between the fragments they cover 30–52, from 64 − 34 to 74 − 22.
A period receives a comparison exactly when it divides at least one of
those separations. For example, period 26 is tested at a separation of 52,
while neither 27 nor 54 is an available separation.

## A consequence for the engraved rows

Positions 33 and 64 both occupy column 29 on adjacent engraved rows.
Their plaintext/ciphertext pairs are S/S and B/N. On ordinary Vigenère
the first requires shift 0, the second shift 12. The pair also requires
unequal shifts in each of the other seven tests; run
`python3 experiments/periods.py --period 31` for the eight witnesses.

Thus an arbitrary row of 31 shifts reused in the same columns cannot explain
the clues under these alphabets and formulas. This also covers restarting
a shorter shift key at the left edge of every full row: that scheme still
assigns the same shift to both letters in column 29. A row-dependent shift
or a change of reading order would alter the test.
[Engraved row boundaries](sources.md#where-the-lines-break)

## An arbitrary substitution at each phase

Drop both alphabet choices and allow each phase its own arbitrary
permutation. For two observations in the same phase there is an exact test:
their plaintext letters agree if and only if their ciphertext letters agree.
This is sufficient as well as necessary for crib compatibility: any partial
one-to-one mapping on a finite alphabet can be completed to a permutation.

Six observed pairs suffice to certify all 19 exclusions. Each row rules
out the separation and all its divisors.

| Positions | Plaintext | Ciphertext | Separation |
| --- | --- | --- | ---: |
| 67, 71 | L, L | V, Z | 4 |
| 31, 65 | E, E | G, Y | 34 |
| 25, 67 | T, L | V, V | 42 |
| 26, 69 | N, N | Q, T | 43 |
| 28, 73 | R, C | P, P | 45 |
| 22, 72 | E, O | F, F | 50 |

The union of these divisors is 1–7, 9, 10, 14, 15, 17, 21, 25, 34, 42, 43,
45 and 50. Exhaustive pair comparison finds no other contradiction.
Thirty periods pass at least one same-phase comparison. Passing establishes
that the two fragments can coexist under the model. It gives no estimate
of how likely the model is.

There are testable consequences outside the cribs. At period 8 the known
inverse substitutions force positions 36, 42, 47, 62 and 79 to read I, N,
L, E and L. Period 11 instead forces position 36 to N: the ciphertext at
36, 68 and 69 is T, but 36 shares a phase with 68 under period 8 and with
69 under period 11. Independent evidence for position 36 could distinguish
the two hypotheses; the current evidence gives no preference. Run
`python3 experiments/substitution.py --period 11` to inspect that case.

## Prior work

The fixed-alphabet exclusions reproduce an existing result. Rondeau's
experiment 0005 lists the same two excluded ranges. Other researchers have
used repeated-letter contradictions for independent substitutions by phase.
The scripts here supply positional witnesses and separate periods that pass
comparisons from periods the cribs cannot test.
[Rondeau's experiment index](https://alexisrondeau.me/k4/priorities/) ·
[Barneyjm's K4 experiments](https://github.com/Barneyjm/kryptos-k4)

For statistical hypotheses about K4, Bean's 2021 paper tests properties
of the ciphertext and cribs against permutation controls. The exclusions
above are deterministic and require no language score or randomness
assumption. [Cryptodiagnosis of “Kryptos K4”](https://ecp.ep.liu.se/index.php/histocrypt/article/view/153)
