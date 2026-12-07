# Durable complete length-24 execution plan

Stage 75 prepares execution of every one of the 15,224 progressive length-24
parents in the independently verified Stage 72 census. The objective and
native Stage 55 optimizer remain unchanged. This artifact records a bounded
24-parent interruption/resume pilot; **the full run has not been launched**.

The Stage 74 timing pilot measured 5.206 seconds for 192 parents on six
workers. Its same-rate full-scope scenario was 6.88 minutes, with a twofold
planning allowance of 13.76 minutes. The proposed execution budget is
15 minutes, with resumable progress if the budget is exhausted.

## Frozen plan

The full scope uses the Stage 74 parent-order hash and six half-open ranges:

```
[0, 2537)
[2537, 5074)
[5074, 7612)
[7612, 10149)
[10149, 12686)
[12686, 15224)
```

Each worker completes at most 32 parents per chunk. There is no quotient,
heuristic parent pruning or incumbent-based truncation: every parent optimum
must be retained. Global ties prefer higher score, then earlier parent
ordinal, then smaller numerical assignment index.

Preparation reconstructs the parent memberships and validates every Stage
72 group, then checks the complete order hash against Stage 74. The plan
binds the catalogue, reference, vocabulary, census, pilot, model counts and
all implementation dependencies used by the controller and optimizer.
Execution requires an existing plan that matches the current manifest.

The intended durable directory is
`/home/leo/.local/state/krypto-k4/progressive24-stage75`. It is outside Git
and is not shared with the ordinary period-26 search or earlier pilots.

## Durable chunks and cursors

Each partition has an exclusive advisory writer lock and a small cursor
file. A completed chunk is stored in its own immutable file, with its exact
ordinal interval, all parent optima, manifest hash and checksum. Its filename
is derived from its global start/end ordinals.

The chunk is flushed, fsynced and atomically installed before the cursor is
advanced. The cursor records each committed filename and checksum plus the
next uncovered ordinal. If a crash occurs after the chunk commit but before
the cursor commit, the next invocation validates and adopts that orphaned
chunk without replacing its bytes or recomputing its completed parents.
Existing chunk files are never overwritten by this controller.

Resume validates the complete cursor history for gaps, overlaps, range and
manifest mismatches. Every saved result must match its exact frozen parent,
contain a valid numerical primer and assignment index, reproduce the original
progressive ciphertext and clues, and match independent fourgram rescoring.
Expected DP work counts are checked as well. A completed or empty tail
launches no native optimizer.

The native child receives the remaining shared monotonic execution budget.
A timeout kills and reaps that child without writing or advancing its
unfinished chunk. Completed files remain durable. Setup and final merge/I/O
are outside this compute deadline; this is not a hard wall-clock guarantee
for the entire command.

## Exact final coverage

A successful final merge requires all six exact planned ranges, complete
cursors and contiguous parent ordinals with no duplicates or omissions.
It revalidates every referenced immutable chunk before sorting the complete
results. Only 15,224 verified parent records can produce
`complete-results.json`. The final artifact retains every complete primer,
alphabet pair, drift, physical reading, score, assignment index and work
counter, rather than retaining only a top-scoring subset.

An incomplete invocation records `budget_exhausted`, the covered parent
count and next cursors. It does not write a complete-family artifact. The
same frozen plan can be resumed with another bounded invocation.

## Bounded pilot and tests

The pilot takes four parents at the start of each planned partition. It
first commits two parents per partition, then resumes the same checkpoints
to complete all 24 parents. Each resumed result matches a separate call
through the unchanged Stage 55 batch helper, including all optimum values,
keys, readings, assignment ties and counters. Original progressive
re-encryption and rescoring are checked throughout.

The bounded pilot completed in 7.136981 seconds, including a 5.188251-second
independent reference batch. Its checkpoints and prepared plan occupy
34,438 bytes. These tiny chunks test durability and equivalence, not
production throughput.

Six focused tests pass. They cover partial resume and immutable bytes,
verified orphan adoption, empty tails, exclusive locks, manifest and chunk
corruption rejection, an actual sleeping-child timeout followed by successful
resume, and exact production-plan coverage. An independent audit verifies
the complete parent order, all pilot optima and checkpoint references, and
rejection of altered scores, identities and coverage gaps. A real native
process timeout leaves its cursor unchanged and a subsequent resume succeeds.
The prepared production plan is checked separately before launch.

## Commands

A fresh bounded pilot:

```
python3 experiments/progressive24_run.py pilot --directory /tmp/k4-stage75-new-pilot --save-results data/progressive24-run-pilot.json
python3 -m unittest discover -s experiments -p test_progressive24_run.py
```

Prepare the full plan without executing it:

```
python3 experiments/progressive24_run.py prepare --directory /home/leo/.local/state/krypto-k4/progressive24-stage75
```

After the controller audit and committed snapshot, execute or resume that plan:

```
python3 experiments/progressive24_run.py run --directory /home/leo/.local/state/krypto-k4/progressive24-stage75 --seconds 900
```

[Controller and validation](../experiments/progressive24_run.py) ·
[Durability tests](../experiments/test_progressive24_run.py) ·
[Bounded pilot artifact](../data/progressive24-run-pilot.json) ·
[Performance evidence](progressive24-pilot.md)
