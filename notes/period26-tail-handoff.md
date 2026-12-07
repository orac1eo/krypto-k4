# Preserving completed ranges when changing the bound engine

Stage 66 prepares a separate controller for handing the remaining Stage 61
ranges to the unary-bound cascade from Stage 65. It preserves every old
checkpoint byte and starts new checkpoint chains at the old durable cursors.
The bounded pilot validates this procedure. This stage does not stop,
snapshot or replace the live Stage 61 production run.

## Evidence and coverage

The original run partitions all 132,665,209 canonical reversal
representatives into six disjoint intervals [start, end). Each checkpoint
records a completed prefix [start, next). The new run receives exactly the
six tails [next, end), including empty tails if an old range is complete.

Before copying, the snapshot command acquires all six original checkpoint
writer locks without waiting. If any lock is busy, it releases every lock
already acquired and creates no snapshot. With all locks held, it checks:

- the original run plan against the exact prescribed six-range partition;
- every old source and data hash by regenerating the Stage 61 context;
- the canonical input file and its digest;
- every checkpoint envelope, contiguous chunk chain, counter identity,
  durable cursor and independently re-encrypted incumbent.

It then copies the original plan, canonical input and six checkpoints
without reserializing them. A durable snapshot manifest records their byte
hashes, old manifest and all six cursors. The snapshot command never stops
a writer and is intended to run only after the original controller and its
children have been quiesced. Locks are an additional exclusion check, not
a substitute for that operational step.

Preparation copies this evidence into a fresh run directory and validates
it again. A new version-66 manifest binds the complete old manifest,
snapshot-file digest, every preserved file digest, current native and
controller sources, Stage 65 sources, unchanged native input, and a new
frozen initial incumbent. That incumbent is the best of the six verified
old checkpoint incumbents under score, original pair ordinal and numerical
assignment order. It may lie outside every remaining tail. All workers
start from this same verified value and then improve their own incumbents;
there is no unrecorded live sharing between workers.

The preserved old chunks stay in their original files and retain their
original source hashes. They are never inserted into a new chunk chain or
relabeled as executions of the new engine. Old-prefix and new-tail counters
remain separate in every progress and final report.

For each shard, validation checks the exact split

```
old prefix: [start, old_next)
new tail:   [old_next, end)
```

and reconstructs the actually completed intervals from the durable cursors.
A final merge accepts full coverage only when the six original production
ranges, old prefixes and completed tails form exactly [0,132665209),
without gaps or overlaps. Only then may it report representation of all
265,330,418 original alphabet-pair labels. Completing a pilot scope never
sets the full-census flag, and `finalize` rejects incomplete or pilot runs.

## New native engine

The native engine retains Stage 61's dense canonical traversal, conversion
to original pair ordinals and tie order. It adds the audited Stage 65 unary
bound between the independent-window and shared-variable bounds. The unary
function is copied unchanged; the complete-key optimizer is unchanged.

The new accounting identities are

```
visited = old_pruned + unary_pruned + shared_pruned + completed
unary_lookups  = (visited - old_pruned) * 2028
shared_lookups = (visited - old_pruned - unary_pruned) * 11076
exact_lookups  = completed * 146276
```

Every new winner is independently re-encrypted and rescored. An unchanged
external seed is allowed; a changed winner must belong to its newly
processed chunk. Equal-score pruning uses original ordinals and preserves
the preferred assignment at the incumbent's own parent.

New checkpoints use the existing durable temporary-file, file-fsync,
atomic-replacement and directory-fsync protocol. Each tail has its own
exclusive writer lock. A subprocess timeout kills and reaps the unfinished
native chunk without moving the durable cursor; resume recomputes that
chunk. An empty tail writes an empty chain and launches no native search.
Each execution has a supplied compute budget of at most eight hours; setup
and final verification lie outside the worker deadline, as in Stage 61.

## Bounded pilot and tests

The pilot declares six disjoint 128-label ranges, evenly spaced across the
canonical census. It processes the first 32 labels of each with the old
engine, snapshots those six interrupted prefixes, prepares the new run and
completes its remaining tails in 32-label chunks. It never uses the live
production directory. The final range exercises noncontiguous original
ordinals in the reversal quotient.

The final pilot completed 192 old-prefix labels and 576 new-tail labels.
The native tail cascade counted 1 independent-window prune, 201 additional
unary prunes, 362 additional shared-variable prunes and 12 exact
completions. Its final verified incumbent remained −238603. The original
Stage 61 engine, run independently over the same tails with the same
frozen seed, returns the identical winner. Every preserved source file
remains byte-identical. The six-worker tail execution took 2.667621
seconds; the complete pilot, including context reconstruction, prefix
validation, copying and old-engine comparison, took 41.492968 seconds
on this loaded host. These small ranges establish handoff mechanics,
not full-family coverage or a new production runtime forecast.

Five focused tests cover preserved prefixes and new chains, interrupted
resume with a seed outside all tails, corrupt manifests and plans,
recomputed-envelope tampering of preserved evidence, old-source mismatch,
a busy fifth source lock with release of earlier locks, empty tails, and
full-union bookkeeping with explicitly synthetic counters. The synthetic
case is a test of coverage logic, not a search result. Tests reject gaps
and report no full coverage for the actual bounded pilot.

## Operational handoff

The intended production sequence is:

1. Review and commit this implementation and its bounded pilot. Keep the
   old run active during that review.
2. Quiesce the old controller, wait for its child processes to exit, and
   record its last durable progress. Do not resume that controller after
   taking the accepted snapshot. An unfinished chunk is not counted.
3. Copy and validate a snapshot under all six old writer locks.
4. Prepare a fresh tail directory. Review its exact six split points,
   preserved-prefix counts, unchanged model/input hashes, selected global
   seed and new source manifest before launching any tail workers.
5. Execute or resume the prepared tail plan, and retain both old evidence
   and new checkpoint chains. Finalize only after the complete union passes
   independent verification.

The commands below describe a future handoff; the pilot does not execute
them against the live run.

```
python3 experiments/period26_tail.py snapshot \
  --source-directory /home/leo/.local/state/krypto-k4/period26-stage61 \
  --snapshot-directory /home/leo/.local/state/krypto-k4/period26-stage61-snapshot

python3 experiments/period26_tail.py prepare \
  --snapshot-directory /home/leo/.local/state/krypto-k4/period26-stage61-snapshot \
  --directory /home/leo/.local/state/krypto-k4/period26-stage66

python3 experiments/period26_tail.py run \
  --directory /home/leo/.local/state/krypto-k4/period26-stage66 --seconds 28800

python3 experiments/period26_tail.py progress \
  --directory /home/leo/.local/state/krypto-k4/period26-stage66

python3 experiments/period26_tail.py finalize \
  --directory /home/leo/.local/state/krypto-k4/period26-stage66
```

A fresh bounded pilot and the tests:

```
python3 experiments/period26_tail.py pilot \
  --directory /tmp/k4-stage66-new-pilot --save-results data/period26-tail-pilot.json
python3 -m unittest discover -s experiments -p test_period26_tail.py
```

[Controller](../experiments/period26_tail.py)
· [Native tail engine](../experiments/period26_tail.cpp)
· [Tests](../experiments/test_period26_tail.py)
· [Pilot artifact](../data/period26-tail-pilot.json)
· [Original canonical production protocol](period26-canonical-production.md)
· [Unary bound](period26-unary-bound.md)
