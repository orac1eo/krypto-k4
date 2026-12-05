# Blind recovery on two worksheet turns with a skipped key cell

Could the 24 public positions recover a message if its writer combined K3's worksheet turns with K2's missed key cell? We encrypted the twelve Stage 5 passages from Carroll, Edgeworth and Whitman. The solver received ciphertext and the letters at the two public spans. It searched both orders of the 42- and 14-column turns, both orders of transposition and addition, ordinary A–Z, periods 3, 5 and 9, and all 96 interior key skips plus an uninterrupted key. These 1,164 settings are a recovery benchmark within the larger worksheet experiment. The K4 ciphertext has zero solutions in this subset. [Worksheet definitions](../experiments/worksheet_composition.py) · [Held-out corpus](language-data.md)

Each passage has its own seeded key and interior skip. All twelve combinations of widths, operation order and period occur once. We tested each message with its natural letters at the clue positions and with the K4 clues inserted. The encoder uses literal key deletion and string transposition. The search instead uses phase equations, tries every unobserved key value, and groups complete readings before scoring them with the Stage 5 trigram model. Only trigrams touching an unrevealed position contribute. Neither the encryption parameters nor the comparison passages enter the ranking function. The two arms reuse the same twelve passages, and this benchmark does not test mechanisms outside the search family.

| Plaintext | Ciphertext | Cases with a crib fit | Exact top readings | Correct hidden letters | Unique correct procedure at top |
| --- | --- | ---: | ---: | ---: | ---: |
| Natural | Clean | 12/12 | 11/12 | 875/876 | 7/12 |
| K4 clues inserted | Clean | 12/12 | 10/12 | 873/876 | 7/12 |
| Natural | One letter changed | 12/12 | 0/12 | 862/876 | 6/12 |
| K4 clues inserted | One letter changed | 12/12 | 0/12 | 860/876 | 6/12 |

Each row generated 258 distinct readings summed across its twelve trials. Every trial had a unique highest trigram score. Several labelled settings can produce the same full reading on a finite message, so exact text recovery need not identify the physical skip. The damage arm increments one ciphertext letter whose source position lies outside the clues for the true route. That operation can preserve every crib equation for the true mechanism while changing a hidden letter in decryption. In all 24 damaged trials the original reading was absent from the enumerated solutions. A solver returning a fluent, uniquely highest-scored full reading on 24 known letters still needs independent verification of the remaining 73.

Run `python3 experiments/worksheet_blind.py` for the four trial groups and the K4 check. [Trial generator and blind search](../experiments/worksheet_blind.py) · [Round-trip test for every returned key in two plants](../experiments/test_worksheet_blind.py)
