# Alphabet recovery when the wheel schedule is known

Twelve independently encrypted English passages test how much the public
positions can determine when the correct wheel schedule is disclosed.
Each passage comes from the Stage 5 held-out corpus. It receives a seeded
random alphabet and coefficients, with wheel periods 2 through 13 used
once each. The encoder advances two integer counters. The solver instead
uses modular differences and packs graph components into distinct ranks.
The seed for trial t, starting at zero, is 13000+t.

The solver receives the correct period, carry offset and three coefficients.
Only the alphabet is withheld. It fits the natural letters at the same
positions as the K4 clues. This is a conditional alphabet benchmark.

| Measurement | Result |
| --- | ---: |
| First fragment admits an alphabet | 12/12 |
| First returned alphabet predicts the complete second fragment | 0/12 |
| Both fragments together admit an alphabet | 12/12 |
| First joint alphabet recovers the complete passage | 1/12 |
| Correct unknown letters in the joint reading | 636/876 |

Every joint reading re-encrypts to its planted ciphertext using the
returned alphabet. The packing routine returns its first feasible alphabet
without language ranking. Its failure to predict the second fragment
measures that completion choice. All twelve true alphabets remain feasible
extensions, as the joint tests confirm. A different completion can give a
different prediction. The results demonstrate ambiguity even after the
wheel schedule has been supplied. They do not estimate recovery performance
for a search that also hides the schedule or ranks every alphabet.

Run `python3 experiments/wheel_controls.py`. A regression test compares the
literal counter encoder with the numerical shift rule for periods 1–7 and
every carry offset, then recovers planted full texts through the graph solver.
[Benchmark](../experiments/wheel_controls.py) · [Test](../experiments/test_wheel_controls.py)
