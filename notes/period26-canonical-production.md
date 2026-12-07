# Certified reversal quotient and production plan

Stage 61 prepares a complete period-26 search over 132,665,209 canonical
alphabet pairs. Each pair stands for exactly two labels in the original
265,330,418-pair census. This stage validates the quotient, range mapping,
checkpoints and execution deadline through a bounded pilot. The full search
has not been launched in this artifact.

## Reversal identity and exact orbit certificate

The model is rank_C(C_i) = rank_P(P_i) + K_i modulo 26. Reversing both
alphabets changes every rank r to 25−r. Consequently the same physical
plaintext and ciphertext satisfy the model with key values −K_i modulo 26.
This identity preserves every plaintext score and every published clue.

The certificate checks all 77,744 catalogue alphabets, not a sample. Every
reversed alphabet exists; reversal is an involution with no fixed alphabet.
Plaintext-side and ciphertext-side group memberships each partition the
entire catalogue. Every member reverses into group 24−g. Thus groups 0–11
pair with groups 24–13, and group 12 is the sole fixed group.

Retain every pair in groups 0–11. In group 12, retain a plaintext member
only if its position precedes that of its reversed alphabet, and retain
all ciphertext members for each chosen plaintext member. No plaintext
alphabet is fixed, so this takes exactly half that group:

| Portion | Canonical pairs |
|---|---:|
| Groups 0–11 | 131,574,119 |
| Group 12: 1,199 plaintext members × 910 ciphertext members | 1,091,090 |
| Total | 132,665,209 |

The original fixed group contains 2,398 × 910 = 2,182,180 labels. Every
omitted pair has one retained mate, and every retained pair has one omitted
mate. The factorized membership certificate establishes the exact count
without enumerating 265 million pairs. It records all group counts, partner
groups, original starts, hashes of retained plaintext slots and the complete
reversal-ID vector hash.

The chosen representative always has the earlier original global ordinal.
Optimizing its numerical assignments therefore preserves the original
score/parent/assignment tie rule. Dense canonical indices are used only for
coverage and checkpoints. The native engine reconstructs original ordinals
before pruning, comparing ties or recording winners. In group 12 this
mapping has real gaps; those gaps are preserved.

## Frozen production plan

Six contiguous half-open ranges cover the dense canonical index exactly:

```
[0, 22110868)
[22110868, 44221736)
[44221736, 66332604)
[66332604, 88443472)
[88443472, 110554340)
[110554340, 132665209)
```

The plan uses six workers and 100,000-label checkpoint chunks. It binds the
quotient certificate, frozen source and data hashes, native input and
verified Stage 57 incumbent into a manifest. The incumbent remains −238603
at original ordinal 26,221. Optional supplied incumbents must pass the same
ciphertext, clue and score verification; a noncanonical candidate is mapped
to its earlier reversal mate with its complete key negated.

A prepared plan is distinct from execution. The run command requires an
existing matching plan. The suggested durable run directory is
`/home/leo/.local/state/krypto-k4/period26-stage61`, outside Git. The production
controller retains the Stage 59 exclusive-writer locks, atomic checkpoints,
checksums, contiguous-prefix validation and independent winner checks.

Each invocation allows at most 28,800 seconds of execution time. The same
monotonic deadline is shared by all workers. Each child process receives the
remaining time as its subprocess timeout. If that timeout expires, the child
is killed and reaped; its unfinished chunk is discarded without advancing
the durable cursor. Resume starts at that cursor. Setup before worker launch
and final verification/checkpoint I/O are outside the compute deadline; this
is not a claim that the whole command has a hard wall-clock deadline.

An incomplete run reports `budget_exhausted`, covered canonical labels and
all next cursors. It does not report complete original-label coverage. Only
six completed ranges with matching manifests can yield a complete result
representing all 265,330,418 original labels. Each worker may need to recompute its currently unfinished chunk after
interruption; committed progress is retained.

## Bounded pilot

The pilot selects six disjoint 1,024-label canonical ranges, evenly spread
across the dense census, and uses 512-label chunks. The final range exercises
the fixed group's noncontiguous original ordinals. Serial and six-worker
canonical runs are also compared with the original Stage 59 engine over the
corresponding original-ordinal segments.

All three evaluations agree exactly:

| Measurement | Result |
|---|---:|
| Canonical labels covered | 6,144 |
| Independent-window prunes | 4 |
| Additional shared-variable prunes | 5,989 |
| Exact completions | 151 |
| Shared-factor lookups | 68,006,640 |
| Exact-factor lookups | 22,087,676 |
| Final incumbent | −238603, unchanged |

The serial orchestrator took 2.850578 seconds, including 1.349015 seconds of
native scan time. Six workers took 0.774050 seconds, a measured 3.68-fold
speedup and 7,937 canonical labels per second. The parallel scan-time sum
was 2.194996 seconds across overlapping processes; it is not parallel wall
time or CPU time. A same-rate full-scope scenario is 16,714 seconds, or
4.64 hours. The ranges are systematic rather than random, and tiny chunks
have substantial setup overhead, so this is an operational scenario rather
than a runtime guarantee.

The canonical native input occupies 5,477,493 bytes. The pilot's checkpoints
and prepared plan occupy 185,833 bytes. Its directory also retains the
5,749,650-byte original input used for independent engine comparison.
Per-worker memory remains bounded by the catalogue and score tables, with
no array proportional to the complete pair census. No paid resources or
remote workers are involved.

## Verification

Six focused tests cover the exact orbit count and inverse mapping, conversion
of a noncanonical seed, resume across a gap in original ordinals, durable
cursor behavior after a subprocess timeout, an actual sleeping-child timeout,
and complete production-plan coverage with no native full-run launch.
The production-plan test mocks chunk execution and confirms that a deadline
result cannot claim complete coverage.

The independent audit checks all canonical block endpoints and 10,000 orbit
involutions, plus 100 complete-reading reversal identities. Twenty-six
boundary parents match both the original Stage 59 engine and the independent
Stage 55 exact optimizer. A separate real 100,000-label native chunk was
interrupted after 0.1 seconds; its durable cursor remained unchanged, and
resuming with a four-label chunk advanced exactly four labels.

The quotient is an exact search reduction. The language objective is still
a fixed fourgram heuristic: even eventual complete optimization would not
prove that K4 uses this family or that its highest-scoring reading is the
intended plaintext.

## Commands

A fresh bounded pilot:

```
python3 experiments/period26_canonical.py pilot --directory /tmp/k4-stage61-new-pilot --save-results data/period26-canonical-pilot.json
python3 -m unittest discover -s experiments -p test_period26_canonical.py
```

Prepare the frozen plan without launching the full search:

```
python3 experiments/period26_canonical.py prepare --directory /home/leo/.local/state/krypto-k4/period26-stage61
```

After review of that plan, the following command executes or resumes it:

```
python3 experiments/period26_canonical.py run --directory /home/leo/.local/state/krypto-k4/period26-stage61 --seconds 28800
```

[Orbit certificate and mapping](../experiments/period26_orbits.py) ·
[Native canonical engine](../experiments/period26_canonical.cpp) ·
[Plan and checkpoint controller](../experiments/period26_canonical.py) ·
[Tests](../experiments/test_period26_canonical.py) ·
[Certificate, plan and bounded pilot artifact](../data/period26-canonical-pilot.json)
