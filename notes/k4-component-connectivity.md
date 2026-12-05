# Connectivity of the saved K4 component-search settings

We applied the exact placement enumeration from Stage 18 to the ten
settings saved by the Stage 17 search on K4. These settings were selected
by their optimized trigram scores. This is an exploratory audit of that
selected set.

Every setting has five observed bipartite graph components. Fixing the
largest component at zero gives 26^4 nominal offset combinations. After
rejecting rank collisions on either alphabet, the following states remain.
The distance is the minimum number of legal component moves from the
first feasible placement to the saved optimized placement, identifying a
common rotation of both alphabets.

| Saved rank | Periods | Coefficients | Legal placements | Connected components | Distance to saved placement |
| --- | --- | --- | ---: | ---: | ---: |
| 1 | 12, 13 | 2, 7, 11 | 410 | 1 | 1 |
| 2 | 9, 11 | 1, 4, 8 | 392 | 1 | 0 |
| 3 | 12, 67 | 1, 22, 15 | 569 | 1 | 1 |
| 4 | 12, 13 | 1, 9, 13 | 544 | 1 | 0 |
| 5 | 12, 26 | 1, 9, 13 | 393 | 1 | 1 |
| 6 | 12, 70 | 1, 22, 10 | 526 | 1 | 0 |
| 7 | 12, 68 | 1, 22, 12 | 614 | 1 | 1 |
| 8 | 12, 13 | 1, 18, 4 | 1,010 | 1 | 2 |
| 9 | 12, 70 | 1, 22, 17 | 663 | 1 | 0 |
| 10 | 12, 70 | 2, 18, 8 | 1,170 | 1 | 0 |

All ten placement graphs are connected, including moves of the component
used to fix the common rotation. Each first feasible placement can reach
every legal observed-letter placement. Five saved answers retain the
initial placement, four are one move away, and one is two moves away.
These endpoint distances do not reveal how many distinct placements were
visited during optimization. No complete search trajectory was saved.

The small legal state sets make independent uniform placement restarts
practical for these ten schedules. Such restarts can change exploration
even when the move graph is connected. The full alphabet completion space
at each placement remains large, and connectivity gives no recovery or
mixing guarantee. The other 216 unit-orbit representatives have not been
covered by this particular audit.

Run `python3 experiments/k4_component_connectivity.py`, or use `--limit 2`
for the first two saved settings. The runner reuses the tested Stage 18
rank-mask enumeration and breadth-first search. [Saved search](../data/two-carry-component-search.json)
· [Connectivity runner](../experiments/k4_component_connectivity.py)
· [Graph definitions and tests](component-connectivity.md)
