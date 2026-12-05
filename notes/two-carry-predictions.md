# What the two-counter witnesses predict outside the clues

All 2,712 surviving schedules admit complete independent plaintext and
ciphertext alphabets. The public fragments touch only 13 plaintext letters
and 14 ciphertext letters. After fixing a valid placement of every observed
letter, the other 13 plaintext letters and 12 ciphertext letters may be
permuted arbitrarily among their respective vacant ranks. This gives exactly

```
13! * 12! = 2,982,752,926,433,280,000
```

complete alphabet pairs per fixed placement. This counts keys. Different
keys can produce the same 97-letter reading.

We computed the letters possible at each position over these completions
for one valid placement per schedule. If the ciphertext letter occurs in
the clues, its rank is fixed. Otherwise its rank can be any vacant
ciphertext rank. Subtract the scheduled shift from each allowed rank. An
occupied plaintext rank gives its fixed letter. A vacant plaintext rank
can hold any of the 13 unobserved plaintext letters. Every letter admitted
by this calculation extends to a full pair of permutations.

Taking the union across the 2,712 schedules leaves **at least 24 possible
letters at every one of the 73 unknown plaintext positions**. The support
sizes are 24, 25 or 26. Consequently this family fixes no additional
plaintext letter from the two public fragments. The arbitrary alphabetical
completions printed by the witness search conceal most of this freedom.

Only one packing of observed graph components is used for each schedule.
Other component translations can enlarge these supports. The reported
sets are therefore lower bounds over the full family. They suffice to
refute a universally forced unknown letter. Supports are marginal sets
for individual positions. Arbitrary combinations across positions need
not be jointly achievable.

Run `python3 experiments/two_carry_predictions.py`. A test compares the
support calculation against all four alphabet completions of a synthetic
case with two vacant entries on each side. [Prediction calculation](../experiments/two_carry_predictions.py)
· [Exhaustive small control](../experiments/test_two_carry_predictions.py)
