# Research assessment after the periodic-key experiments

K4 remains unsolved. Stages 26–40 improve the distinction between an
incompatible construction, an unsuccessful search and a model that can fit
the clues without providing evidence for its own correctness. They have
not independently established any unpublished plaintext letter.

## What changed

| Evidence | Consequence | Boundary |
| --- | --- | --- |
| Stage 26 searched every feasible anchored two-counter schedule and observed placement, using 1.263 billion proposals. Stage 32 refined forty retained readings. | These particular searches produced no coherent full message. | Optimization over unused alphabet letters was finite. The arbitrary-alphabet family is not excluded. |
| Stages 28–30 recovered more planted texts but retained feasible errors scoring above truth. | Better optimization cannot by itself repair the language objective. | Recovery experiments supplied schedules and observed ranks; their success rates do not measure blind K4 recovery. |
| Stages 31–35 rejected the fixed keyword-alphabet catalogue, including all independent carry phases and two specified worksheet routes. Stage 36 rejected the specified moving single-rotor model. | These are exact exclusions of explicit mathematical families. | Different alphabet generation, stepping rules, additional state or untested routes remain open. |
| Stage 37 reproduced the official PK8–PK10 ciphertexts from published constructions. | Periodic-key sums and composed routes now have concrete experimental sources. | Reproduction with published keys is not cryptanalytic recovery, and these CTF mechanisms are not evidence of Sanborn's algorithm. |
| Stages 38–39 rejected the four PK8 periods and the fixed word-key rule in all eight minimum-dimensional surviving period sets. | A short algebraic certificate replaces search for the primary model; exact image enumeration removes redundant key decompositions in the follow-up. | Larger period sets, other vocabularies and other key-generation rules remain open. |

The position-69 identity in [Stage 38](periodic-key-sums.md) is especially
useful. It converts the first public fragment into a definite prediction
that contradicts the second under every tested alphabet/sign convention.
It depends on neither a language model nor a search budget. Conversely,
three surviving 24-dimensional families fit any assignment of the 24 clue
values. Their exact crib agreement supplies no discrimination. Counting
independent keystream dimensions exposes this difference more clearly than
counting named key entries.

Stage 39 enumerates all 162 remaining full keystreams in its selected
minimum models. Each component of each stream fails the frozen word-key
catalogue, even with the other components unrestricted. That strengthens
the stated key-structure exclusion without broadening its period scope.
[Exact word-key test](periodic-word-keys.md)

Stage 40 rejects the PK8 four-key sum for all 2,341 tested ragged spiral
permutations, both operation orders and eight rank/sign conventions. Its
single-period search leaves 2,407 fits at periods 22–26, including 1,080
that saturate the clue equations. Those survivors predict at most two
individual letters of the second fragment from the first. The geometric
family and empty-cell convention remain additional hypotheses, not
consequences of the complete rectangular PK9 construction.
[Spiral experiment](spiral-periodic-keys.md)

## Assumptions that still carry the results

All experiments use the repository's 97-letter transcription and the
published positions of the two plaintext fragments. A transposition moves
the corresponding ciphertext positions; it does not license moving the
plaintext clues to favorable locations. Tests with independent encoders
are essential because a route/inverse or clock-coordinate mistake can
produce a convincing but false exclusion.

The fixed-rank experiments distinguish ordinary and KRYPTOS alphabets.
The keyword experiments allow a larger explicit catalogue. The rotor test
allows an arbitrary wiring while retaining its stated rank coordinates
and stepping law. These freedoms are different, so an exclusion in one
row cannot silently become an exclusion under arbitrary alphabets in
another.

The CTF recipes are source-derived mechanisms. The clock models, arbitrary
rotor wiring and ragged transfers are conjectural K4 applications. Keeping
that distinction prevents historical clues from becoming post-hoc labels
for numerical fits. EAST-to-BERLIN prediction remains a useful structural
diagnostic, but both fragments have informed earlier research; it is not
a statistically untouched holdout.

## A bounded next test of noncommuting layers

Test two periodic substitutions separated by a fixed transposition. This
is different from adding several periodic keys in one coordinate system
or placing their sum entirely before or after a route. If R maps an output
position j to its input position, use zero-based coordinates and define

```
C_rank[j] = P_rank[R[j]] + U[R[j] mod p] + V[j mod q]  (mod 26).
```

Pulling the route back to plaintext coordinates gives a second key indexed
by the permuted position. It generally cannot be combined with the first
as an ordinary periodic sum. The composed CTF construction motivates
examining this interaction, without establishing a connection to K4.

Freeze a small initial experiment before inspecting its outputs. Use the
two K3 worksheet orders, 42→14 and 14→42, and the PK9 top-right downward
spiral at width 12 with the explicitly stated row-filled ragged rule.
Let p and q independently range over 4, 5, 6 and 7. Use ordinary or KRYPTOS
ranks independently at the input and output, and allow either sign on
the plaintext term. This gives 384 labelled settings. All key entries are
free; their origins and signs are absorbed in those entries. These are
chosen bounds, not a claim to exhaust layered classical ciphers.

Fit the first fragment over the fields modulo 2 and 13. Record the rank,
the exact joint restrictions imposed on the second fragment and a short
contradiction certificate for rejected settings. At most fourteen named
key entries, with at least one constant-transfer redundancy, prevent this
family from saturating all 24 clue equations. For any survivor, count the
distinct complete keystreams before deciding whether to enumerate them.
An independent encoder should first recover planted texts with both keys
withheld and test the two coordinate systems explicitly.

Additional compute is warranted if the fixed family survives the second
fragment, succeeds on new planted controls without disclosed keys, and
admits a small enough remaining space to verify complete readings. A larger
language-search budget instead needs a separate demonstration that it
improves new-sample recovery without merely maximizing a known scoring
error. Another favorable English fragment or a fit obtained by adding
free parameters is insufficient justification.
