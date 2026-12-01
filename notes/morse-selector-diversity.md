# Inventory bounds for an arbitrary Morse source

A fixed substitution preserves the number of distinct letters passing through
its table. For a 97-unit signal, its inventory is the sum of those counts
over dot, dash and silence. A letter used in two states contributes twice.
The K3 window has inventory 52. Allowing any Morse source yields a minimum
of 40. With three-unit letter gaps throughout, the minimum is 44.
[Fixed K3 window](morse-k3-recovery.md) · [Crib constraints](morse-selectors.md)

The alphabet comprises the 26 Morse letters. Either end of K4 can cut a
mark or gap. One orientation applies to the entire signal. The two public
cribs must admit a single fixed bijection per state. Each row counts distinct
97-unit waveforms. A waveform possible in both directions occurs once in
the union. Each compatible waveform receives equal weight in the mean.

| Gaps (units) | Orientation | Compatible waveforms | Minimum inventory | Mean inventory |
| --- | --- | ---: | ---: | ---: |
| 3 | Forward | 17,959,485,948 | 44 | 55.9518 |
| 3 | Reverse | 21,144,585,138 | 44 | 55.6106 |
| 3 | Either | 25,587,331,726 | 44 | 55.6800 |
| 3 or 7 | Forward | 142,194,120,435 | 41 | 54.6030 |
| 3 or 7 | Reverse | 167,727,440,790 | 40 | 54.3168 |
| 3 or 7 | Either | 198,084,782,388 | 40 | 54.3845 |

The K3 schedule requires fewer occupied slots than the mean across these
signals on K4. The rarity measured on English in Stage 9 answers a different
question. It keeps the K3 schedule fixed and varies the plaintext. The
uniform waveform average describes the size and shape of this search space.
Historical Morse traffic requires a source distribution. [Crib likelihood
under models of Morse traffic](morse-crib-likelihood.md)

## Counting schedules

Enumerating the two crib intervals gives two compatible patterns. They
differ at position 74. For each pattern, the finite automaton tracks the
set of Morse-letter suffixes reachable after reading the current waveform.
To count the union, track forward and reverse suffix sets together.
Counting accepted paths in this deterministic automaton counts every
distinct waveform once. For each state and ciphertext letter, forbid that
state at every occurrence of the letter and count again. The difference
gives the number of schedules using that slot. Sum over slots and divide
by the total number of schedules to obtain the mean.

For any specified schedule, a hidden letter is determined whenever its
(state, ciphertext letter) pair occurs at a crib site. Every table retains
at least two unused plaintext letters, so the other sites each admit more
than one value. Assign cost one to each hidden position that repeats a crib
pair and take the shortest path. The minimum is five when unit 74 is a dash
and seven when it is silent, in both gap conventions and orientations.
The fixed K3 schedule determines 18 hidden sites. The minimum of five
counts sites after specifying a schedule. Their positions can vary.

## Establishing the minimum

The interval solver tiles the window with letters and their trailing gaps.
The first and last tiles may be clipped. A selected tile fixes the state
of every position it covers and requires a successor at its end until the
right boundary is reached. For each distinct ciphertext letter, charge one
slot plus one if it uses a second state and one if it uses all three.
With a candidate of cost D, constrain the total to at most D − 1 and
repeat until the SAT solver reports infeasibility. A separate suffix
automaton accepts the final witness as a legal source window.

| Gaps | State at 74 | Forward minimum | Reverse minimum |
| --- | --- | ---: | ---: |
| 3 | Dash | 47 | 47 |
| 3 | Silence | 44 | 44 |
| 3 or 7 | Dash | 44 | 44 |
| 3 or 7 | Silence | 41 | 40 |

The following rows attain the overall minima. Each line has 97 units. The
first uses forward letters and three-unit gaps. The second uses reversed
letters and both gap lengths.

```text
___---___---___---___._---_.___._.___._.___._---___._---___---_---_._---___---___._---_---_---___
_______.___.___._.___._---_.___._._._._______._______._______._---_._---___._._______._______.___
```

Run `python3 experiments/morse_selector_diversity.py` for counts, means and
the shortest-path bound. With `python-sat==1.8.dev24` installed, pass
`--solver cd195` for the attaining schedules and infeasibility checks, or
`--solver g4` to repeat them with Glucose. Small exhaustive tests compare
the interval and automaton calculations against literal Morse transmissions.
[Implementation](../experiments/morse_selector_diversity.py) ·
[Tests](../experiments/test_morse_selector_diversity.py)
