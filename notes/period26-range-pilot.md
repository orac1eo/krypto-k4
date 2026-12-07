# Checkpointed parallel ranges for period-26 completion

Stage 59 combines the Stage 57 exact evaluator and Stage 58 shared-variable
bound in one native range engine. It validates bounded parallel execution
and resumable progress. No complete-family search was launched.

## Frozen scope and result

Six half-open ranges contain 1,024 labels each:

```
[0, 1024)
[53065878, 53066902)
[106131757, 106132781)
[159197636, 159198660)
[212263515, 212264539)
[265329394, 265330418)
```

Both a serial run and a six-worker run process these exact ranges, with
512-label checkpoint chunks. The native engine locates each global ordinal
using cumulative group sizes and quotient/remainder, without expanding the
265,330,418-pair Cartesian census. Every range starts with the verified
Stage 57 incumbent, score −238603 at ordinal 26,221. Local improvements
would propagate to later chunks of that range; workers do not exchange
unverified candidates.

The cascade applies the cheap independent-window bound, then the shared
endpoint-variable bound, then exact completion. The objective, alphabet
catalogue, period, clue layout and free key phases remain unchanged.

| Measurement | Serial | Six workers |
|---|---:|---:|
| Labels covered | 6,144 | 6,144 |
| Independent-bound prunes | 14 | 14 |
| Additional shared-bound prunes | 5,991 | 5,991 |
| Exact completions | 139 | 139 |
| Shared-factor lookups | 67,895,880 | 67,895,880 |
| Exact-factor lookups | 20,332,364 | 20,332,364 |
| Checkpoint chunks | 12 | 12 |
| Sum of native scan times | 1.235291 s | 2.263240 s |
| Sum of native process times | 2.383766 s | 4.145759 s |
| Orchestrator wall time | 2.735975 s | 0.820348 s |

Both runs retain the same incumbent. All counters and winning-key fields
agree exactly. The parallel run achieves 7,490 labels per second and a
measured 3.34-fold speedup over the serial orchestrator.

The serial scan-time sum excludes input parsing, alphabet allocation and
wildcard-table setup, giving about 4,974 labels per second for the actual
range kernel. The parallel scan-time sum is the sum of overlapping process
wall intervals; it is neither CPU time nor the parallel critical path.
It must not be divided into the total labels to claim parallel throughput.
The measured orchestrator wall time is the available end-to-end comparison.

Using the observed parallel rate unchanged over all labels gives 35,427
seconds, or 9.84 hours. This is a same-rate scenario for a small fixed sample,
not a runtime guarantee. Setup dominates these deliberately short chunks;
larger chunks amortize it. Conversely, survivor density, worker imbalance,
host contention and later incumbents may change the rate.

## Checkpoint and tie guarantees

Each native process reads one content-addressed input file and returns a
single contiguous chunk result. The Python controller verifies its range,
counts, incumbent order, winner ordinal, full ciphertext re-encryption and
fourgram score before writing progress.

A per-range advisory `flock` permits only one writer for a checkpoint path.
Checkpoint files contain the next uncovered ordinal, complete chunk records,
the incumbent and a manifest binding all executable source dependencies,
reference text, catalogue, vocabulary, model counts, census, initial seed
artifact and serialized native input. The envelope includes a checksum.

A checkpoint is written to a temporary file, flushed and fsynced, atomically
replaced, and followed by a parent-directory fsync. A crash before replacement
can lose at most the current chunk; it cannot advance the durable cursor.
On resume, the controller checks hashes and range identity, requires contiguous
chunk coverage, validates all accounting, and independently re-encrypts and
rescores every saved winner. A completed resume performs no native scan.

The result merger requires exactly the declared disjoint range set, complete
cursors, identical manifests and matching coverage counts. Gaps between the
six declared pilot ranges are intentional; this validates the pilot's union,
not coverage of the full census.

Ties prefer higher score, then earlier global pair ordinal, then smaller
assignment index. An equal bound is pruned only when its ordinal is strictly
later than the incumbent's. The incumbent's own parent is examined again,
so even a valid seed whose assignment is not the smallest tied assignment
cannot suppress the preferred answer.

The benchmark command refuses existing serial or parallel checkpoint
directories. Otherwise a completed resume could incorrectly appear as a
near-instant search benchmark. Resume behavior is tested through the range
API separately.

## Resource use and production proposal

The serialized shared input occupies 5,749,650 bytes. The native executable
is 41,056 bytes. The twelve saved range checkpoints across both runs occupy
40,143 bytes; lock files are empty. Native storage consists mainly of the
77,744 alphabet/rank records, one fourgram table and one radix-27 wildcard
table, about 22 MB before group arrays, allocator and runtime overhead.
Storage does not grow with the number of enumerated pair labels. Each worker
has its own arrays; the Python controller retains one shared catalogue.
This is an allocation estimate, not a measured peak-RSS claim.

A full-run plan would split all N labels into six contiguous ranges
[floor(iN/6), floor((i+1)N/6)), using fixed checkpoint paths inside a dedicated
run directory. Start with 100,000-label chunks to measure contention and
checkpoint latency; consider one-million-label chunks only after that
measurement. The serial kernel rate here implies roughly 20 seconds per
100,000 labels or 201 seconds per million, before contention. Checkpoint
history would grow by one compact record per chunk, not per candidate.

A separate, independently audited reversal-symmetry quotient could reduce
the required parent evaluations. It is not present in this engine or pilot,
and no speedup from that proposed quotient is included in these results.
The production launch still requires a frozen range plan, disk location,
reviewed executable and operational budget.

## Verification and reproduction

Six focused tests cover direct native comparisons at four declared global
ordinals, interruption/resume equivalence, completed-resume idempotence,
manifest mismatch, checkpoint corruption, exclusive writer locks, exact
merge coverage, global tie ordering, and rejection of reused benchmark
directories. The four native parent completions match the independently
implemented Stage 55 exact engine.

An independent audit reconstructed all 6,144 cascade decisions through the
separate Stage 58 bound engine and optimized all 139 surviving parents with
the Stage 55 engine. All counts and optima agree. Additional native tests
with constant zero weights verify earlier-parent ties, same-parent assignment
ties and preservation of an earlier external incumbent.

Use a fresh checkpoint directory for each timed run:

```
python3 experiments/period26_ranges.py --checkpoint-directory /tmp/k4-stage59-new-run --save-results data/period26-range-pilot.json
python3 -m unittest discover -s experiments -p test_period26_ranges.py
```

[Native range engine](../experiments/period26_ranges.cpp) ·
[Checkpoint controller](../experiments/period26_ranges.py) ·
[Focused tests](../experiments/test_period26_ranges.py) ·
[Pilot artifact](../data/period26-range-pilot.json)
