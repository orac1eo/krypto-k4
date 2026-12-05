# Recovery when observed components can move

This experiment reuses the four Stage 16 passages, independent alphabet
pairs, disclosed schedules and seeds. Each search starts with the first
feasible packing of the observed letters. Component translations can now
move those letters jointly while maintaining every crib equation. The
optimizer also swaps unobserved letters. Each run has three restarts, with
either 3,000 or 30,000 proposals per restart. The four true plaintexts and
encryption alphabets are used only for evaluation.

| Trial | Hidden letters correct at 3,000 | Hidden letters correct at 30,000 | Score at 3,000 | Score at 30,000 | True text score |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 31/73 | 49/73 | −201015 | −186222 | −182325 |
| 1 | 25/73 | 22/73 | −211790 | −199760 | −179268 |
| 2 | 20/73 | 16/73 | −248293 | −242881 | −171629 |
| 3 | 17/73 | 17/73 | −242408 | −221341 | −156308 |
| Total | 93/292 | 104/292 | | | |

Neither budget recovers a complete passage. Every returned reading
satisfies the clues and re-encrypts to the planted ciphertext. All eight
scores remain below the corresponding true-text score, demonstrating
incomplete optimization. Increasing the budget improves the score in
every trial, while reducing letter accuracy in two trials. Thus score
improvement alone is an unreliable recovery measure here.

Component moves were accepted 1, 9, 4 and 3 times at the smaller budget,
and 39, 31, 10 and 23 times at the larger budget. The moves release the
previously fixed component locations, but their acceptance and inverse
correctness do not prove that every feasible packing can be reached.
These four conditional trials provide limited evidence for scaling the
current optimizer to a much larger K4 search budget.

Run `python3 experiments/two_carry_component_controls.py`. A dedicated
regression checks all 26 offsets on overlapping translation paths,
collision rejection, the exact inverse operation, preserved permutation
alphabets and unchanged observed letters outside the selected component.
An independent counter encoder checks the optimized reading's full
re-encryption and all crib letters.
[Benchmark](../experiments/two_carry_component_controls.py)
· [Move tests](../experiments/test_two_carry_component_search.py)
