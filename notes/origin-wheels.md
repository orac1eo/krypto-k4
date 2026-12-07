# Carry clocks with earlier physical origins

The previous two-carry search started both clocks at the first K4 letter.
This experiment uses three specified starting counts. Origin 0 preserves
that baseline. Origin 336 counts the ciphertext letters in K3, using
`data/k3.json`. Origin 771 counts the cells preceding K4 on a 31-column
inscription, including punctuation, using (25−1)×31+(28−1) from K4's recorded
first row and column. These are alternative counting hypotheses. The K3
letter count and the physical cell count use different punctuation rules.
[Inscription coordinates](sources.md)

For zero-based K4 position i and origin h, the shift is

```
a*i + b*(floor((i+h)/q)-floor(h/q))
    + d*(floor((i+h)/r)-floor(h/r)) + c  (mod 26).
```

All coefficients and c are free modulo 26. Any shift accumulated by the
linear term before K4 is absorbed in c. Plaintext and ciphertext alphabets
remain independent. The keyword test uses the same 77,744 distinct
alphabets as Stage 31.

## Finite coverage of every positive carry period

For each origin, construct the complete 97-position carry vector at every
period from 1 through h+97. Larger periods produce the same all-zero vector
as h+97, because the last sampled global position is h+96. Deduplicate only
identical full vectors, retaining every equivalent period in the finite
range. The zero-vector group also represents all periods above the bound.
The resulting pattern counts are 97, 163 and 161 respectively. Every
unordered pair of patterns is tested, with all coefficient assignments.
Interchanging the carry patterns is covered by interchanging their free
coefficients.

| Origin | Finite period bound | Distinct patterns | Pattern pairs | Cycle-consistent coefficient labels | Injective within each component | Keyword plaintext matches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 97 | 97 | 4,753 | 1,046,656 | 2,712 | 0 |
| 336 | 433 | 163 | 13,366 | 3,620,344 | 5,460 | 0 |
| 771 | 868 | 161 | 13,041 | 3,515,226 | 2,940 | 0 |

The zero-origin run reproduces the earlier 2,712 labels exactly. Extended
origins permit additional arbitrary-alphabet settings at the necessary
constraint stage, but all three origins still give zero at the first
keyword join. Thus none of the catalogue plaintext alphabets fits these
origins even with an unrestricted ciphertext alphabet. The full catalogue
pair join consequently also returns zero.

Cycle consistency and within-component injectivity are necessary tests.
The positive counts in those columns do not establish simultaneous packing
of every component into two complete alphabets. The keyword rejection uses
those necessary conditions and repeated-cipher rank differences, so it
requires no arbitrary-alphabet packing search. Every catalogue pair that
could survive would be checked against all clues and full re-encryption.

The three origins were specified before this run. The result covers every
positive period for each specified common origin. It leaves other origins,
independently chosen origins for the two clocks, alternative clock updates
and alphabets outside the keyword catalogue open.

Run `python3 experiments/origin_wheels.py`. The output retains all equivalent
finite-period groups for each full carry vector. Three tests check the
zero-origin symbolic equations against the existing implementation,
full-vector coverage and the unbounded zero tail, and an independently
encoded origin-336 plant with periods 400 and 431. The last test reconstructs
the entire plaintext despite both periods exceeding 97.
[Experiment](../experiments/origin_wheels.py)
· [Tests](../experiments/test_origin_wheels.py)
· [Keyword catalogue and joins](keyword-wheels.md)
