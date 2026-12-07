# A unary bound before the shared-variable cascade

Stage 65 tests a cheaper admissible bound on all 1,072 frozen Stage 58 sample
labels. It does not modify, stop or restart the active Stage 61 search.
The experiment uses two fixed, independently verified incumbents: the
original Stage 57 score −238603 and a captured Stage 61 score −224005.
No sample membership, variable priority or scoring parameter was changed
after inspecting the results. A preliminary 64-parent microbenchmark
motivated this comparison; those parents are included in the larger sample.
These are development benchmarks, not a held-out performance evaluation.

## Relaxation

For each scored four-letter window, retain one of the key variables present
in that window. Choose it by one of three fixed cyclic priority orders:
(0,1,2), (1,2,0), or (2,0,1). For each of the retained variable's 26 values,
maximize the window weight over arbitrary physical letters in the remaining
unknown positions. The radix-27 wildcard table supplies these maxima.

Sum all windows retaining the same variable into a 26-entry unary factor.
Then maximize each of the three unary factors independently and add the
fixed-window constant. For priority order q, this gives

```
U_q = fixed + sum_v max_{k_v} sum_{w retaining v under q}
                              max_{other unknown letters} weight(w).
```

Every actual key's window score is at most the corresponding relaxed score,
so its full score is at most U_q. Take min(U_0,U_1,U_2). The minimum of valid
upper bounds remains an upper bound. Each U_q is also no greater than the
old sum of independent window maxima, because it shares retained key values
across windows.

The unary bound and the Stage 58 endpoint-variable bound are not ordered in
general: they preserve different dependencies. The cascade may safely use
both. It must not assume that one always dominates the other.

The implementation evaluates all three priorities, without outcome-dependent
early termination. Each parent reaching this tier uses 2,028 wildcard-table
lookups: 3 × (52 + 24 × 26) = 2,028.
The next shared-variable tier uses 11,076 lookups and a 26^3 factor-sum
maximization. The fourgram objective and global parent/assignment tie rule
are unchanged. An equal bound is pruned only for an original ordinal later
than the incumbent's; the same parent is reconsidered for assignment ties.

## Frozen comparisons

The 1,072 ordinals, exact optima and original/shared bounds come from the
saved Stage 58 artifact. Inspection mode independently completes every
parent again and checks exact score, winning assignment and both previous
bounds against that artifact. All 1,072 records match, and each satisfies

```
exact optimum <= unary bound <= independent-window bound.
```

The second fixed incumbent has original ordinal 89,100,361, plaintext
alphabet ID 9,438, ciphertext alphabet ID 59,373 and assignment index 1,390.
Its complete key and reading are re-encrypted and rescored before use.
It is a valid candidate in the model, not a claimed K4 solution.

For each seed, run three paired repetitions of the full native baseline
and unary cascades. Execution order is baseline/unary, unary/baseline,
baseline/unary. Each timing includes parent decoding and every bound or
exact completion required by that cascade. Process timings additionally
include startup, input parsing and table initialization. The active six-worker
search continues during these measurements; contention affects timings.

| Seed | Cascade | Old-bound prunes | Unary prunes | Shared prunes | Exact completions |
|---|---|---:|---:|---:|---:|
| −238603 | Baseline | 2 | 0 | 1,043 | 27 |
| −238603 | Unary tier | 2 | 334 | 709 | 27 |
| −224005 | Baseline | 164 | 0 | 908 | 0 |
| −224005 | Unary tier | 164 | 867 | 41 | 0 |

| Seed | Baseline scan median | Unary scan median | Measured scan speedup | Baseline process median | Unary process median |
|---|---:|---:|---:|---:|---:|
| −238603 | 0.671758 s | 0.557589 s | 1.20× | 0.982746 s | 0.798523 s |
| −224005 | 0.471460 s | 0.078858 s | 5.98× | 0.723797 s | 0.328349 s |

These are measured complete cascades on identical inputs under each seed.
The stronger incumbent makes the inexpensive relaxation much more useful.
Comparing the original-seed baseline directly with the stronger-seed unary
cascade gives 8.52× by scan medians and 2.99× by process medians. Those ratios
come from the measured endpoints, not multiplication of assumed independent
speedups. They are not predictions for the complete census or six concurrent
workers. The sample is systematic, and the stronger seed's effect on this
sample need not match every remaining group.

## Verification

Three focused tests use a constant positive table, a random strictly positive
table and a random signed table. The random tables use fixed seeds 65013 and
65014. For the random cases, an independent Python implementation literally
enumerates the omitted physical letters for every retained-key value and
priority. Its bound matches the native result exactly. Separate literal
window factors are optimized by the previously audited Stage 55 engine and
match the native exact score and assignment. The constant positive case also
checks a same-parent assignment tie. These controls establish that the bound
does not depend on scores being negative.

An independent audit checks all 1,072 saved optima and bound inequalities,
both seeds' cascade counts, paired timing summaries, and literal relaxation
factors for additional declared parents. The live Stage 61 source files,
checkpoints and process configuration remain unchanged.

## Incumbent sharing and migration design

The experiment supports testing a combined unary tier and verified shared
incumbent in a future execution stage. Sharing alone mainly avoids exact
completions; pairing it with the cheaper tier can also avoid shared-factor
construction. The two effects should be measured together.

A shared incumbent file would contain the model/input hashes, original
ordinal, alphabet IDs, assignment and score. A coordinator would verify its
complete key, ciphertext, clues and score, compare the full deterministic
winner order, then atomically replace the file under a writer lock. Workers
would read and verify a snapshot only before starting a chunk.

Each chunk must record its supplied incumbent separately from its returned
winner. That incumbent may come from outside the worker's range, but its
validity is independently checkable. Resume validation must accept a returned
winner only if it is the verified supplied incumbent or was found inside
the covered chunk. Merely editing a current checkpoint's best score would
break both its provenance and its manifest guarantees.

The current Stage 61 controller cannot express that new seed provenance.
An audited migration would therefore use separate versioned code and a new
manifest, validate each frozen predecessor checkpoint with the original
controller, and record its manifest/hash and covered prefix as an imported
certificate. New chunks must start at exactly the predecessor's next ordinal.
The final coverage verifier must validate both the imported prefixes and the
new tails without gaps or overlap. Such a handoff requires stopping old
writers at a controlled boundary or waiting for their execution budget to
expire. No migration, writer interruption or production launch is performed
by this stage.

## Reproduction

```
python3 experiments/period26_unary_bound.py --save-results data/period26-unary-bound.json
python3 -m unittest discover -s experiments -p test_period26_unary_bound.py
```

The artifact records the frozen sample hash, all inspected parent bounds,
exact optima, both verified seeds, every paired run, native/controller source
hashes and the underlying input manifest.

[Native cascades](../experiments/period26_unary_bound.cpp) ·
[Paired benchmark and verification](../experiments/period26_unary_bound.py) ·
[Literal controls](../experiments/test_period26_unary_bound.py) ·
[All inspection and timing results](../data/period26-unary-bound.json)
