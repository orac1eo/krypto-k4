# Discovery controls with the column order withheld

## Prespecified Stage51 experiment

Use one new 97-letter passage per held-out author, starting at
floor((normalized_length − 97)/16), in the pinned Gutenberg archive.
Verify the archive hash and disjointness from all Stage19 and Stage29
windows before encryption. Do not select or replace passages based on
results. Seeds are 51013, 51014 and 51015 in the fixed author order.

For each passage draw a shuffled eight-column order and an independent
26-entry numerical key. Use outer convention trial modulo eight. Encrypt
with the fixed width-12 ragged spiral followed by the shuffled downward
columns. Give the solver the ciphertext and only plaintext positions
22–34 and 64–74. Supply the mechanism, widths and period 26, but withhold
the column order, numerical key and outer convention.

Search all 40,320 orders and all eight conventions. Complete every
consistent key mask over all 26^3 assignments using the unchanged Stage49
factor engine and frozen fourgram objective. No screening, vocabulary
restriction, heuristic search or score tuning is allowed. Report the
highest-scoring reading, exact and hidden-letter recovery, truth score,
true-parent optimum, top 100 and a digest of all parent winners. Retain
all outcomes, including failures. Search budget is approximately a few
minutes for all three cases based on Stage49 throughput.

The model architecture and period are disclosed. These controls test
column-order discovery beyond Stage49's supplied route and 85 fixed
plaintext letters; they do not test discovery of the architecture itself.

## Results

All three new passages were recovered exactly, including all 73 withheld
letters. The global winner also recovers the planted column order and
outer convention in each case.

| Passage | Fitting parents | Completions | Full recovery | Total seconds |
| --- | ---: | ---: | --- | ---: |
| Carroll, offset 6,721 | 13,680 | 240,439,680 | 97/97 | 34.56 |
| Edgeworth, offset 43,337 | 12,240 | 215,130,240 | 97/97 | 31.96 |
| Whitman, offset 33,885 | 13,680 | 240,439,680 | 97/97 | 36.68 |

The search tested 322,560 order/convention settings per case and enumerated
696,009,600 labelled completions in total. The measured total is 103.20
seconds, including candidate generation and Python verification. Native
completion times were 15.68, 14.03 and 17.20 seconds respectively; the
all-order fitting scans took approximately four seconds each.

| Passage | Truth / optimum score | Next labelled completion score |
| --- | ---: | ---: |
| Carroll | −141,008 | −156,366 |
| Edgeworth | −138,470 | −150,304 |
| Whitman | −146,992 | −159,587 |

These integer scores use exactly the frozen fourgram objective from
Stage49. In each case the true text is the unique top-scoring labelled
completion, separated from the second score. No parent optimum outscores
truth. All retained candidates independently satisfy the known letters,
re-encrypt to the planted ciphertext and reproduce their native scores
under the Python scorer.

This closes a limitation of the preceding conditional controls: the
correct column order and 23 observed key slots were not handed to the
search. The same engine can recover natural messages after searching all
unknown column orders and completing every compatible key. It strengthens
the diagnostic value of the Stage49 search within this exact family, but
three plants do not establish universal recovery or exclude a different
mechanism for K4. The period, operation order, geometry and finite alphabet
family remain supplied assumptions. No score threshold is promoted to a
proof of invalidity.

## Reproduction and checks

The new fixture records the archive hash, normalization, deterministic
selection rule and hashes of both earlier passage fixtures. Rebuilding
checks the archive before extraction and rejects overlap with all 21 prior
research passages. Two tests independently reproduce each planted
ciphertext with the literal grid/turning-walker encoder, verify that the
true key satisfies all recovered phase constraints and check all passage
intervals for overlap.

The fitting function receives only ciphertext and the 24 observations.
The true column order and key are consulted after the all-order search,
for control evaluation. The result artifact stores every global top-100
candidate, its route/convention metadata, the true-parent optimum and a
SHA256 digest over all per-parent winners. Parent winners are serialized
as `[parent_metadata, winner]` compact JSON records followed by newlines,
in lexicographic route and convention order. A second digest records all
order/convention fit statuses using the Stage48 byte encoding.

```
python3 experiments/keyed_spiral_discovery.py --archive /tmp/k4-gutenberg.zip --save-results data/keyed-spiral-discovery.json
python3 -m unittest discover -s experiments -p test_keyed_spiral_discovery.py
```

The archive path may be replaced with any local copy matching the pinned
hash. Omit `--archive` to use the checked-in
[passages](../data/english-discovery-windows.json).
[Full results](../data/keyed-spiral-discovery.json)
