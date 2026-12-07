# Searching every feasible two-counter schedule and observed placement

The earlier K4 placement search selected ten schedules using a trigram
ranking. This run covers all 226 unit representatives of the 2,712
compatible labelled schedules from the anchored two-counter experiment.
They contain 140,388 legal observed-alphabet placements after fixing the
largest component's common rank translation to zero. Every placement gets
three restarts of 3,000 proposals under the fixed fourgram objective, for
1,263,492,000 proposals in total.

The schedules still use independent alphabets and the shift
`a*i + b*floor(i/q) + d*floor(i/r)` modulo 26. Both counter phases are
anchored at zero. Periods run from 1 through 97, covering larger anchored
periods because those make no increment within the inscription. This
exhausts the feasible schedules and observed placements in that family.
The finite optimization of unused alphabet letters supplies no optimality
bound on any placement.

## Ordering, verification and checkpoints

Settings and legal placement tuples are sorted lexicographically. The seed
for global placement index j is 25013000+j. Alphabet completion and random
initialization follow the existing native optimizer. Batches contain 512
jobs and share one integer fourgram table per process. Python independently
recomputes every returned score and checks all known plaintext positions,
all ciphertext letters and the fixed observed alphabet ranks.

Each verified native batch is saved atomically to a temporary checkpoint
file. The checkpoint directory is keyed by a fingerprint of source files,
model fixtures, compiler identification, settings, seed and budgets.
Restarting the same command reuses completed batches after verification.
The final report hashes all result records in job order and retains the
twenty highest-scoring distinct readings under each of two criteria.

Fourgram ranking uses the optimization objective. Lexical ranking uses the
fixed stationary word model as a separate assessment of the returned texts.
The lexical score never guides the annealer. Its top readings are selected
from the single best fourgram result returned for each placement, so this
run does not optimize word likelihood throughout the key space.
[Native engine](native-wheel-search.md) · [Word model](lexical-model.md)

A preflight batch of 512 jobs took 3.270 seconds including process startup,
weight serialization and result verification. One hundred lexical scores
took 0.0212 seconds. Those timings forecast roughly fifteen and a half
minutes for the complete run on this machine. Actual measured totals and
all source digests are recorded with the final results.

Run `python3 experiments/native_k4_search.py`. Optional `--restarts` and
`--proposals` change the per-placement budget. `--checkpoint` supplies a
checkpoint directory explicitly and rejects an incompatible configuration.
The default checkpoint directory is temporary. No compiled executable or
complete intermediate candidate archive is committed.

## Complete-run results

The run returned 140,370 distinct complete readings from 140,388 placements.
Eighteen results duplicated a previously returned text. The highest
fourgram score was −206.031 at (q,r,a,b,d) = (4,25,1,12,24), with reading

```
QARZQWKBUTCXOTDOWWESTEASTNORTHEASTDUBBLIQQVWQGHYOUNEERSAWTHAVEMBERLINCLOCKEDEDOESIWQMCUUKBZHZKRMW
```

The highest lexical log likelihood was −278.323397 at (4,25,2,11,22),
whose fourgram score was −223.049. Its reading was

```
WYZYPBMHZONBRHXETBYBREASTNORTHEASTRZLTXXTWWNJUSTBEIWASBUTRQUIETBERLINCLOCKPXUCAZMEZKVSJICOLDCONVI
```

Both winning schedules were absent from the earlier selected ten. Neither
reading forms a coherent complete message. Lexical ranking chose a
different text, while remaining restricted to the fourgram optimizer's
returned candidates. The scores give no calibrated probability of a K4
solution and the finite-budget search cannot reject the whole family.

The measured run time after setup was 897.084 seconds. Native batch calls
including serialization and Python verification took 853.781 seconds, and
lexical assessment took 33.000 seconds. The remaining time includes job
construction, checkpoint writes and result bookkeeping. No timing includes
a repeat of the annealing search.

The ordered stream of all verified result records has SHA-256 digest
`d3bad34078d3bca441b9a488eac3a57cf792159b0e6b6cedd485aa328d74febe`.
[Complete budget, provenance and top readings](../data/native-k4-search.json)

A checkpoint-only replay reverified all 140,388 saved results without new
annealing proposals. It reproduced the placement counts, distinct-text
count, complete ordered result digest and both full top-twenty lists. The
replay took 63.726 seconds after setup. The committed artifact retains the
original run's measured timings.

## Checkpoint handling after the recorded run

The committed search artifact records the runner source from commit
`c43718c`. A later checkpoint-only change adds an exclusive directory lock,
unique atomic temporary files and immutable configuration handling. Restored
records now also have their schedule, alphabet permutations and observed
rank placements checked against the expected job. These changes intentionally
produce a new runner fingerprint for subsequent searches. They do not change
the native annealing procedure or the recorded result stream. The concurrency,
failed-publish, mixed-configuration and restored-record cases are covered by
focused tests, including replay through the normal entry point without
invoking the search again.
