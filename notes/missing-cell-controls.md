# How often does a shuffled inscription first fit by period 22?

The modular 98-cell worksheet with one linked deletion first fits K4 at period 22. Two labelled settings survive there. To calibrate the choice of period we drew 999 permutations of all 97 ciphertext letters with Python's `Random(11022).sample`, preserving the ciphertext inventory, the two crib positions and their plaintext. Every shuffled inscription gets all 60 invertible steps modulo 99, all 98 linked holes, both orders of operations, and eight alphabet and sign conventions. Each period therefore has 94,080 labelled settings. [Linked-cell experiment](../experiments/missing_route_cell.py)

| First fitting period | K4 | Number of shuffles |
| --- | ---: | ---: |
| 1–20 | 0 | 0 |
| 21 | 0 | 3 |
| 22 | 1 | 537 |
| No fit through 22 | 0 | 459 |

A fit at a period as short as K4's occurs in 540 of 999 shuffles. At period 22 alone, 538 shuffles have at least one fit and 393 have at least two. Adjacent hole choices can give the same constraints on the known letters. These counts describe settings with their physical labels retained and make no assumption that those settings are independent. The control checks the period threshold within this route family. The wider choice of route families remains exploratory.

For each pair of crib sites sharing a phase, compute the required ciphertext rank difference from the two plaintext letters. Group settings with identical lists of comparisons, retaining their multiplicities. The 94,080 period-22 settings yield 44,176 distinct lists. For a particular comparison, a bit in a Python integer records which shuffled inscriptions satisfy it. Intersecting these masks and summing multiplicities gives the same counts as testing each setting separately. A short-message test compares both methods across four periods and eight shuffled ciphertexts.

Run `python3 experiments/missing_cell_controls.py --earliest` to reproduce both the period-22 comparison and the first fitting periods. [Batched comparison](../experiments/missing_cell_controls.py) · [Direct enumeration check](../experiments/test_missing_cell_controls.py)
