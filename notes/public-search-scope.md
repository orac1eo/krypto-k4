# Comparing two published K4 search scopes

Stage 69 audits two public repositories at pinned commits. Their large
dictionary counts do not subsume this repository's independent
keyword-alphabet pair search. Several published summaries also use
elimination to describe statistically unremarkable survivors; those cases
are not proofs of inconsistency with the public letters.

This is a source and evidence-log audit. No external program was imported,
executed or reproduced. The [manifest](../data/public-search-scope.json)
records SHA-256 digests and Git blob IDs for 16 inspected files, together
with pinned source links and the comparisons below.

| Repository | Inspected revision |
| --- | --- |
| [keithadler/kryptos](https://github.com/keithadler/kryptos/releases/tag/v1.0.0) | `714e7c252165e106b2b827eacab156c4005f2b90`, release v1.0.0 |
| [Barneyjm/kryptos-k4](https://github.com/Barneyjm/kryptos-k4/tree/2db2722cc3f18c52d4d8369d7adc5a1db7e859d7) | `2db2722cc3f18c52d4d8369d7adc5a1db7e859d7` |

## Dictionary size is not a Cartesian-pair scope

Keith Adler's dictionary routine varies one alphabet W at a time. Its five
ordered plaintext/ciphertext roles are (W,AZ), (AZ,W), (W,W), (KRYPTOS,W)
and (W,KRYPTOS), each under difference and sum conventions. It does not
enumerate two independently chosen dictionary alphabets. W is constructed
from a unique keyword prefix followed by unused A–Z letters. Our Stage 54
catalogue also admits KRYPTOS remainder order and full reversals, so neither
the alphabet construction nor the pair scope should be inferred from the
headline dictionary count alone.
[Dictionary routine](https://github.com/keithadler/kryptos/blob/714e7c252165e106b2b827eacab156c4005f2b90/dictalpha.py)
· [Alphabet construction](https://github.com/keithadler/kryptos/blob/714e7c252165e106b2b827eacab156c4005f2b90/attacks.py)

The retained log reports 208,671 distinct alphabets from 234,454 words and
nine nonzero survivor categories, all at period 26. Their counts sum to
**68,273**. The routine prints every crib-compatible alphabet and performs
no full-message key completion. Its input dictionary paths are local system
files; the inspected routine and summary do not retain their contents or
hashes, so this audit does not establish exact overlap with our vocabulary.
[Dictionary evidence](https://github.com/keithadler/kryptos/blob/714e7c252165e106b2b827eacab156c4005f2b90/results/09_dictionary_alphabets_summary.txt)

The accompanying search discussion dismisses these one-constraint
survivors as chance-level fits. That can guide effort allocation, but it
cannot mean that no compatible key exists. For the period-26 clue layout,
three numerical key phases remain unobserved, giving 26^3 completions per
compatible alphabet pair. Our finite optimization stages address that
remaining question explicitly and retain the distinction between an
incoherent optimum and mathematical exclusion.
[Published interpretation](https://github.com/keithadler/kryptos/blob/714e7c252165e106b2b827eacab156c4005f2b90/SEARCH.md)
· [Stage 57 scope](period26-bound-pilot.md)

## Progressive schedules have their own alphabet restrictions

The pinned progressive routine uses the same primer-plus-drift equation
as Stage 64, with primer lengths through 26 and drifts 1–25. Its default
alphabets are only A–Z and KRYPTOS; an environment option adds theme
alphabets. The retained default log contains eight period-26 settings,
each satisfying one repeated-phase equation. These are compatible
settings, not contradictions. That result does not classify arbitrary
rank alphabets or our full independent keyword-alphabet catalogue.
[Progressive routine](https://github.com/keithadler/kryptos/blob/714e7c252165e106b2b827eacab156c4005f2b90/attacks.py)
· [Retained output](https://github.com/keithadler/kryptos/blob/714e7c252165e106b2b827eacab156c4005f2b90/results/01_periodic_progressive_autokey_hill.txt)

## The later repository repairs a reporting threshold, within a narrower role set

Barneyjm's linear-model preparation defaults to requiring at least eight
left-null constraints over both prime fields. Its dictionary scanner again
varies one alphabet A across five roles involving A, A–Z and KRYPTOS.
When both sides use A, they use the same candidate, not two independent
catalogue entries. The field-nullspace method is exact within a selected
model, but the minimum-check filter determines which models are selected.
[Model filter](https://github.com/Barneyjm/kryptos-k4/blob/2db2722cc3f18c52d4d8369d7adc5a1db7e859d7/scripts/cokernel.py)
· [Role loop](https://github.com/Barneyjm/kryptos-k4/blob/2db2722cc3f18c52d4d8369d7adc5a1db7e859d7/scripts/gap1.py)

A later script explicitly repairs the omission of ordinary periods 17,
18, 23 and 24. Its log reports no matches across 1,801,148 alphabet labels
under those roles. Its separate period-25/26 completion loop uses only
A–Z/KRYPTOS on each side; every such configuration fails the cribs before
completion starts. It does not complete independent dictionary pairs at
period 26. Other scripts explore small theme-alphabet Cartesian products,
so this distinction concerns the large dictionary routines, not every
experiment in the repository.
[Correction and completion loop](https://github.com/Barneyjm/kryptos-k4/blob/2db2722cc3f18c52d4d8369d7adc5a1db7e859d7/scripts/longper.py)
· [Evidence](https://github.com/Barneyjm/kryptos-k4/blob/2db2722cc3f18c52d4d8369d7adc5a1db7e859d7/results/longper.out)
· [Theme-pair loop](https://github.com/Barneyjm/kryptos-k4/blob/2db2722cc3f18c52d4d8369d7adc5a1db7e859d7/scripts/round3.py)

## A concrete scope witness and resolved timeout cases

Our existing Stage 57 construction uses these two alphabets:

```
plaintext:  BOREKYPTSACDFGHIJLMNQUVWXZ
ciphertext: CLIFKRYPTOSABDEGHJMNQUVWXZ
```

They come from BORE and CLIFF with KRYPTOS remainder order. The audit
independently re-encrypts its saved 97-letter reading with its complete
period-26 key and verifies all 24 public letters. Neither alphabet has an
affine rank relation to A–Z or KRYPTOS, and the two do not have one to each
other. Thus trivial rank rotations, reversals or common unit rescaling do
not turn this construction into one of the five single-variable roles.
The manifest retains the full calculation. This is an incoherent
feasibility witness demonstrating a scope distinction, not a K4 solution
or a claim that its keywords belong to an unretained external dictionary.
[Original witness](../data/period26-bound-pilot.json)

The pinned Quagmire log also reports timeouts for independent arbitrary
alphabets at lengths 11, 12, 14, 18 and 21. Our Stage 60 certificates exclude
all five. For a shared arbitrary alphabet under Beaufort, the published
summary leaves lengths 13 and 18 unresolved; Stage 62 supplies direct
exclusion certificates and completes the feasible-length classification
through 26. These are specific additions to the recorded results, not a
reason to dismiss the earlier work.
[Quagmire log](https://github.com/keithadler/kryptos/blob/714e7c252165e106b2b827eacab156c4005f2b90/results/14_quagmire_III_IV_python.txt)
· [Stage 60](arbitrary-periodic-alphabets.md)
· [Stage 62](common-beaufort.md)

The practical consequence is to compare equations, alphabet roles,
selection filters and proof status before treating another search as
coverage of ours. The inspected repositories provide useful prior work,
but neither audited dictionary routine closes the independent-pair family
currently being optimized here.
