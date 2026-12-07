# Direct lexical ascent on retained wheel readings

Starting from each candidate, enumerate the original and every swap of two
unobserved letters within either alphabet. Accept the neighbor with the
highest lexical score only when it strictly improves the current score.
Repeat until no improvement exists or 20 moves have been accepted. Ties
preserve the current state. This deterministic rule uses the existing
lexical model, with no additional training or parameter changes.

The first experiment starts from all 16 Stage 22 finalists for the first
Edgeworth passage, trial 4. One trajectory reaches the complete plaintext
in three moves, correcting all five hidden-letter errors. Its endpoint is
the highest lexical scorer across all 16 trajectories. The true score is
−184.9924. The next endpoint scores −236.0085. The correct wheel schedule
was supplied to the original search. The 16 candidates came from its
screening and refinement procedure, without using truth for their ranking.

A separate diagnostic starts from each of Stage 20's twelve fourgram
results with the true observed-letter ranks supplied. Lexical ascent
recovers nine complete passages, compared with five in the starting set.
The development group recovers three of four passages and 279/292 hidden
letters. The other-author group recovers six of eight and 560/584 hidden
letters. All trajectories stop at local optima before the 20-move limit.
These diagnostics disclose observed ranks as well as schedules.

Trials 1 and 8 remain incorrect with respectively 60 and 50 hidden letters
correct. Their lexical scores remain below the true texts by 30.4203 and
73.7418 natural-log units, showing incomplete local optimization. Trial 10
ends with 72 hidden letters correct and changes Y to X at position 60,
turning `UNFALTERINGLY` into `UNFALTERINGLX`. Its score −183.7158145931 is
slightly above the true score −183.7161667429, a difference of 0.00035215.
This strict comparison uses the implemented fixed lexical objective and
shows that its highest score need not identify the true text, even when
the error is only one letter.

The first Edgeworth case was already examined in earlier scoring and
recovery experiments. The twelve diagnostic passages were also previously
used. These results establish recovery on the recorded cases and expose
remaining optimization and ranking failures. They provide no estimate of
success on newly selected texts or on K4.

Every reported endpoint passes independent ciphertext reproduction,
public-letter checks and score recomputation. The record includes the
entire accepted trajectory, move identities, stopping reason, labelled
neighbor evaluations and distinct texts scored. A regression verifies
that ties cause immediate stopping. Another independently planted case
requires multiple improving swaps and verifies full recovery.

Run `python3 experiments/lexical_refinement.py --save-readings data/lexical-refinement.json`.
[Experiment](../experiments/lexical_refinement.py)
· [Trajectories](../data/lexical-refinement.json)
· [Tests](../experiments/test_lexical_refinement.py)

An independent calculation using exact integer counts and Decimal arithmetic
at 50 and 80 digits reproduces the positive difference as
0.0003521498023766468856 natural-log units. It sums token lengths directly
and uses neither the trie nor the optimized escape recurrence.
Run `python3 experiments/lexical_precision.py` to reproduce this check.
[High-precision audit](../experiments/lexical_precision.py)
