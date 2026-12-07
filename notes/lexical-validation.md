# Validation on nine disjoint passages

This experiment fixes nine new 97-letter passages before evaluating any
recovery outcomes. For each of the three held-out books, take starts at
floor((L−97)j/8) for j equal to 2, 4 and 6. These intervals are checked for
overlap against each other and the twelve earlier intervals selected with
j equal to 1, 3, 5 and 7. The pinned Gutenberg archive's SHA-256 digest is
verified before extraction. Text normalization matches the earlier corpus.
The nine selected passages all remain in the reported results.

Trial t uses seed 29013+t for independent shuffled plaintext and ciphertext
alphabets and setting (3+t, 7+t, 5, 7, 9). The solver receives the correct
wheel schedule and true observed-letter ranks. Native fourgram annealing
uses three restarts of 30,000 proposals. Its retained reading then receives
the unchanged deterministic lexical ascent, capped at 20 improving swaps.
Neither language model is retrained or tuned on these passages. Hashes of
both model fixtures are recorded and checked before and after the run.

Native search recovers six of nine complete passages and 633/657 hidden
letters. Lexical refinement recovers seven of nine and 638/657 hidden
letters. All three Carroll and all three Edgeworth passages are recovered;
one of three Whitman passages is recovered. Every returned reading passes
full re-encryption and public-letter checks. Every lexical trajectory stops
at a local optimum before the step limit.

The first failure, trial 7, changes D to M at positions 10 and 18. Its
lexical score −209.6570 exceeds the true score −212.0635 by 2.4064 natural-log
units. This is a new wrong-text preference under the fixed objective on a
passage outside the earlier diagnostic set. The second failure, trial 8,
retains 17 wrong hidden letters and scores −243.2164 against the true text's
−186.9393. That endpoint demonstrates incomplete local optimization.

The validation separates new passages from the development examples while
retaining the same three literary works. It supplies the correct schedule
and observed ranks, so it measures conditional recovery rather than a blind
search over schedules or alphabet placements. Nine passages cannot establish
a broad success rate, and the wrong-text preference prevents interpreting
lexical ranking as exact verification. The two failures remain part of the
validation without changing the model or rerunning selected parameters.

Run `python3 experiments/lexical_validation.py --save-readings data/lexical-validation.json`.
To regenerate the passages, also supply `--archive /path/to/gutenberg.zip`.
The fixture records source offsets, selection rule and hashes. The result
records every text, ciphertext, alphabet pair, seed, model hash, native
reading and accepted lexical trajectory.
[Experiment](../experiments/lexical_validation.py)
· [Passage provenance](../data/english-validation-windows.json)
· [All outcomes](../data/lexical-validation.json)
· [Pinned corpus](language-data.md)
