# Retaining the complete one-swap neighborhood

Stage 25 retained one fourgram winner at each legal observed-letter
placement. Its second development plant lost the true text from the
returned candidates. This experiment expands every retained reading by
all single swaps of two unobserved plaintext-alphabet letters, and all
single swaps of two unobserved ciphertext-alphabet letters. The original
reading is included. The rule treats all eligible letter pairs equally.

Every generated alphabet pair decrypts the original ciphertext, preserves
the public letters and re-encrypts the entire reading. Distinct readings
are scored once using the fixed lexical model. Neither fourgram score nor
knowledge of the correct text filters the neighbors. A separate diagnostic
restricts the parents to the true observed placement. The main result uses
all 593 retained placements from the two development plants.

| Trial | Parent readings | Labelled neighbors including originals | Distinct readings | True text present | Lexical winner exact |
| --- | ---: | ---: | ---: | --- | --- |
| 0 | 185 | 25,345 | 25,153 | Yes | Yes |
| 1 | 408 | 65,688 | 65,207 | Yes | Yes |

Trial 0 keeps its already recovered truth. Trial 1 restores the two wrong
letters through a plaintext-alphabet swap and selects the complete true
text. The lexical margins over the next distinct readings are 11.2635 and
6.2032 natural-log units. These are candidate-set score margins without a
calibrated success probability. The true-placement-only diagnostics also
recover both texts, considering respectively 137 and 161 labelled neighbors.

The two cases are development examples, and the expansion was motivated
by the observed two-letter error in trial 1. Exhausting all eligible swaps
avoids encoding the particular erroneous letter pair into the algorithm,
but the experiment remains selected around a known failure. The result
establishes recovery within these neighborhoods. It does not establish
recovery of other texts, unknown schedules or K4. Larger errors may require
multiple moves, which this experiment does not enumerate.

The two full expansions took approximately 9.44 and 23.10 seconds, including
verification and lexical scoring. The native engine, language models and
source candidate artifact were unchanged.

Run `python3 experiments/lexical_neighbors.py --save-readings data/lexical-neighbors.json`.
The result records counts and the top ten distinct readings for each arm,
including their alphabet keys, parent index, placement and swap. Regression
tests verify the full combinatorial neighbor count, preserved observed
ranks, and restoration of an independently planted plaintext.
[Experiment](../experiments/lexical_neighbors.py)
· [Recorded results](../data/lexical-neighbors.json)
· [Tests](../experiments/test_lexical_neighbors.py)
