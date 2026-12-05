# Moving the observed alphabet components

The Stage 16 pilot held the ranks of every observed letter fixed. In its
conditional controls this lost most of the recoverable hidden letters when
the first feasible component placement differed from the true placement.
The new optimizer can translate an observed bipartite graph component by
the same amount in both alphabets. Every edge difference is preserved.

Before applying a translation, it checks each alphabet separately for
collisions with observed ranks outside the component. On each side, the
translation is an injective partial map from source ranks to destination
ranks. Its directed paths are closed into cycles by sending each endpoint
back to its path's start. Applying this completed permutation relocates
unused letters displaced by the component while preserving a complete
alphabet. Reversing the translation reverses this rank permutation.

Thirty percent of proposals attempt a component translation. The rest
swap two unobserved letters in one alphabet. Each restart randomizes the
unobserved letters and begins with the same first feasible component
placement. The temperature decreases from 3,000 to approximately 60 in
integer trigram-score units, as in Stage 16. Only trigrams touching unknown
plaintext positions are scored. Every reported reading is checked against
both the public fragments and all ciphertext letters.

This expands the reachable placements without establishing exhaustive
coverage. Single-component translations can encounter a placement where
all useful destinations collide with another observed component. Joint
component moves or independent placement restarts may be required to
reach other regions. A failure at a finite proposal budget cannot exclude
the two-counter cipher family.

[Component moves and optimizer](../experiments/two_carry_component_search.py)

## Conditional recovery

The four Stage 16 natural-English plants were reused, with the true schedule
supplied and the first feasible component placement as the starting point.
At three restarts of 3,000 proposals, the new optimizer recovered 93 of 292
hidden letters. Increasing the budget to 30,000 proposals per restart
raised that total to 104. Neither budget recovered a complete message.
All eight returned scores were lower than the scores of the true texts.
The true text therefore remained a better language-model objective than
the result in every trial. More proposals improved scores while reducing
letter accuracy in some trials.

This experiment demonstrates a remaining search failure under a known
mechanism. It leaves both placement reachability and optimization within
reachable placements as possible explanations. It cannot use a poor K4
score to reject the two-counter family.
[Trial scores and recovery counts](two-carry-component-controls.md)

Run `python3 experiments/two_carry_component_controls.py` for both budgets.
The K4 pilot uses `python3 experiments/two_carry_component_search.py`, with
three restarts of 3,000 proposals per unit representative and the same
seed schedule as Stage 16. The optional `--restarts` and `--proposals`
arguments specify a different search budget.

## Matched K4 pilot

The 226 unit representatives each received three restarts of 3,000
proposals, matching Stage 16's budget and seed schedule. The best score
improved from −229.892 to −228.423. Its schedule is (q,r,a,b,d) =
(12,13,2,7,11), and its reading is

```
WYZMBRONUTMRSXGREBYGLEASTNORTHEASTWASUPOITJUDYRIEROMARVTMELSTHEBERLINCLOCKSPISASDYKERYCARFLXLDBEH
```

This remains an incoherent reading. The best run accepted four component
translations across its three restarts. Acceptance counts in the result
file describe the whole run, including moves outside the final best state.
The second-ranked schedule accepted zero component translations, illustrating
how little placement exploration some runs achieve at this budget.

The top ten complete keys and readings are recorded in
[the result file](../data/two-carry-component-search.json). All passed exact
crib and ciphertext checks. The small score improvement and the conditional
recovery failures leave the broader family unresolved.
