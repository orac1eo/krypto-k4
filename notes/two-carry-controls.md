# Conditional recovery with disclosed wheel settings

Four natural English passages from the Stage 5 held-out corpus were
encrypted using independently shuffled plaintext and ciphertext alphabets.
The wheel settings were disclosed. For trial t from zero through three,
the periods are 3+t and 7+t, and the coefficients are 5, 7 and 9. Alphabet
and optimizer seeds are 160130+t. Each trial uses the natural letters at
the public K4 positions as clues.

The first arm supplies the true ranks of every letter occurring in a clue
pair. The optimizer shuffles and searches only the remaining letters. The
second arm supplies the first feasible alphabet packing returned from the
same clues. Both arms use three restarts and 3,000 proposals per restart.

| Trial | Hidden letters correct with true clue ranks | Hidden letters correct with first packing |
| --- | ---: | ---: |
| 0 | 64/73 | 35/73 |
| 1 | 50/73 | 16/73 |
| 2 | 66/73 | 17/73 |
| 3 | 71/73 | 17/73 |
| Total | 251/292 | 85/292 |

Neither arm completely recovered any of the four passages. All eight
returned readings satisfy their clues and re-encrypt to their planted
ciphertext. These are conditional optimization experiments. The settings
are known, the sample is small, and the first arm additionally discloses
correct observed ranks. The weaker result for the first packing shows how
fixing a feasible placement can prevent recovery even under a correct
schedule. The failure to finish the true-rank cases also shows that the
current search budget can miss plaintext inside its permitted state space.
A low score on K4 therefore cannot exclude the two-carry family.

Run `python3 experiments/two_carry_controls.py`. The test suite verifies
observed-rank preservation and complete re-encryption, and independently
checks that unit scaling of both alphabets and all coefficients preserves
the ciphertext. [Benchmark](../experiments/two_carry_controls.py)
· [Tests](../experiments/test_two_carry_search.py)
