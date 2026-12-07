# Progressive length-24 completion: bounded parallel pilot

Stage 74 benchmarks exact completion on 192 declared parents from the
15,224-parent progressive length-24 census. It does not run all parents.
Every parent has five free primer entries at zero-based phases 10–14;
the other nineteen entries are forced. The full implicit completion space
contains 180,882,068,224 labelled keys.

## Frozen ordering and sample

Parent order is drift, plaintext-signature group, plaintext member, then
ciphertext member, preserving the catalogue order within each group.
Memberships are regenerated and compared with Stage 72 before sampling.
The artifact binds the complete 15,224-parent order with SHA-256, along
with the census, model counts, native engine, wrapper and prior ordinary
period-24 results.

Six disjoint half-open ranges each contain 32 parents:

```
[0, 32)
[3038, 3070)
[6076, 6108)
[9115, 9147)
[12153, 12185)
[15192, 15224)
```

The same 192 jobs run first as six serial batches and then as six concurrent
batches. Drift is absorbed into each ciphertext rank before calling the
unchanged Stage 55 optimizer. Every returned reading is independently
re-encrypted with the original progressive schedule. Full result dictionaries
must agree between serial and parallel execution, including keys, readings,
assignment ties and all optimizer counters.

## Measured result

| Measurement | Serial | Six workers |
|---|---:|---:|
| Parents optimized | 192 | 192 |
| Batches | 6 | 6 |
| Sum of native batch-process intervals | 24.857365 s | 25.617853 s |
| Orchestrator wall time | 26.639276 s | 5.206391 s |

The measured wall-time speedup is 5.12×. Native batch times include process
execution, model parsing and optimization; they are not isolated kernel
measurements. Concurrent native intervals overlap and must not be treated
as parallel wall time.

Both modes perform exactly 178,988,160 DP transitions and 729,998,592
fourgram-factor lookups. Those work counts are for one evaluation of the
192-parent sample; benchmarking evaluates it twice. The implicit sampled
key space is 2,281,224,192. No implicit key-space count is described as
literal brute-force work.

All 32 sampled drift-zero parents independently agree with the saved Stage
55 scores, readings, complete keys and assignment ties. The best sampled
progressive score is −235727; its reading is incoherent. This sample maximum
is not a complete length-24 result.

## Forecast and proposed execution budget

Applying the observed six-worker rate unchanged to 15,224 parents gives
412.823 seconds, or 6.88 minutes. A twofold planning allowance gives
825.647 seconds, or 13.76 minutes. This allowance is an explicit engineering
margin, not a statistical confidence bound. The DP work dimensions are
identical for every parent, but host load, allocation, checkpoint I/O and
worker scheduling can still change elapsed time.

A concrete proposal is a 15-minute execution budget, six stable contiguous
partitions of the frozen parent order, and 32-parent checkpoint chunks.
No full execution is launched by this stage. An approved implementation
would atomically save each completed chunk with its exact ordinal range,
full optima, model/source/order hashes and a checksum, then advance a
per-partition cursor. An exclusive writer lock, resume-time original-equation
verification and exact final coverage checks should follow the already
audited checkpoint patterns. An interrupted chunk may be recomputed; completed
parent optima must remain durable. Global result ties should use score,
original parent ordinal and assignment index.

A single observed RSS snapshot during the parallel portion showed the Python
controller at about 150.8 MiB and individual native workers at approximately
12.2–19.5 MiB, totaling about 232 MiB. This was not a measured lifetime peak.
Keeping batches fixed at 32 bounds temporary worker storage independently of
the total parent count. Allowing 512 MiB–1 GiB of memory headroom is a practical
planning choice, not an established peak-memory guarantee.

The sampled result records occupy 156,885 bytes when formatted independently.
Scaling that representation to all parents projects approximately 12.44 MB
of result data, before manifests and chunk metadata. Streaming completed
chunks avoids retaining a second full result copy in memory.

## Verification

Two focused tests pass. One checks the exact six ranges and all 192 saved
original-ciphertext reconstructions, scores and work counts. The other fixes
three of the five free primer values in a planted drift-13 case, then compares
the remaining 676 possibilities under the original progressive equation
with the corrected-ciphertext optimizer, including assignment ties.

Independent audit of this pilot is a separate acceptance step. No existing
Stage 55, Stage 72 or Stage 73 source is changed.

```
python3 experiments/progressive24_pilot.py --save-results data/progressive24-pilot.json
python3 -m unittest discover -s experiments -p test_progressive24_pilot.py
```

[Bounded benchmark](../experiments/progressive24_pilot.py) ·
[Independent reduced brute force](../experiments/test_progressive24_pilot.py) ·
[All sampled optima and timings](../data/progressive24-pilot.json)
