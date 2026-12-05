# Can component moves reach the planted key?

The four natural-English controls used in Stage 17 failed to recover a
complete message at either tested proposal budget. We enumerated their
observed-letter placements to check whether the starting placement and
true placement lie in disconnected parts of the move graph.

A state specifies one cyclic rank offset for each bipartite crib-graph
component. Translating all components by the same amount leaves the cipher
unchanged, so the largest component is fixed at offset zero. Legal states
have no collision between distinct observed letters on either alphabet.
Recursive placement with rank masks enumerates these states exactly.

An edge changes one component's offset while preserving legality. Moving
the largest component is included. Restoring its offset to zero subtracts
the move from every other component offset. Omitting these simultaneous
changes in normalized coordinates would remove legal optimizer moves.

| Trial | Crib components | Nominal normalized states | Legal states | Connected components | Distance from first placement to truth |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 4 | 17,576 | 185 | 1 | 2 |
| 1 | 4 | 17,576 | 408 | 1 | 3 |
| 2 | 6 | 11,881,376 | 2,785 | 1 | 9 |
| 3 | 7 | 308,915,776 | 28,001 | 1 | 6 |

All four placement graphs are connected. The true observed-letter ranks
are reachable from the optimizer's first placement in the stated minimum
number of component moves. At a fixed placement, swaps of unobserved
letters generate every completion of both alphabets. Every legal component
translation also extends to the full alphabet move used by Stage 17.
Consequently the full key state space for each of these four fixed
schedules is connected after identifying the common rank rotation.

Reachability gives no guarantee that annealing visits the needed states.
The shortest placement paths ignore trigram scores, temperature, rejected
proposals and the unobserved alphabet permutations. The Stage 17 failures
remain compatible with slow exploration or score barriers. They cannot be
attributed to disconnected legal placements on these four controls. The
calculation does not establish connectivity for every K4 schedule.

The inputs exactly reproduce Stage 17's four passages, seeds 160130 through
160133, schedules (3+t, 7+t, 5, 7, 9), natural letters at the public
positions, and first feasible alphabet placement. Run
`python3 experiments/component_connectivity.py`. A small control compares
all quotient edges against literal component translations and checks the
anchored-component edge explicitly. [Enumeration](../experiments/component_connectivity.py)
· [Move comparison](../experiments/test_component_connectivity.py)
