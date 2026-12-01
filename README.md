# Kryptos K4

Reproducible experiments on the 97-letter fourth passage of Jim Sanborn's
*Kryptos*. Positions start at 1 throughout the repository. The transcription,
engraved row breaks and known plaintext are in [data/k4.json](data/k4.json).
See the [source notes](notes/sources.md) for provenance.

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

## Reproduce

From the repository root, with Python 3.8 or later and its standard library:

```sh
python3 experiments/periods.py
python3 experiments/substitution.py
python3 experiments/substitution.py --period 8
python3 -m unittest discover -s experiments
```
