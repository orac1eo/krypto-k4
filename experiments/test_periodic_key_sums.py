import unittest
from itertools import cycle, product
from random import Random
from string import ascii_uppercase

from material_clue import CONVENTIONS
from periodic_key_sums import PRIMARY, design, dual_weights, evaluate, fit, forced_mask
from periods import ALPHABETS


class PeriodicKeySumTests(unittest.TestCase):
    def test_independent_cyclic_key_plant_recovers_full_reading(self):
        rng = Random(38013)
        keys = [[rng.randrange(26) for _ in range(period)] for period in PRIMARY]
        wheels = [cycle(key) for key in keys]
        truth = (ascii_uppercase * 4)[:97]
        plain, cipher = ALPHABETS['KRYPTOS'], ascii_uppercase
        ciphertext = ''.join(cipher[(plain.index(p)+sum(next(wheel) for wheel in wheels)) % 26] for p in truth)
        positions = list(range(22, 35)) + list(range(64, 75))
        cribs = [(i, truth[i-1]) for i in positions]
        result = evaluate(ciphertext, cribs, PRIMARY)
        convention = CONVENTIONS.index((plain, cipher, -1))
        outcome = result['outcomes'][convention]
        self.assertTrue(outcome['training_fits'])
        self.assertTrue(outcome['joint_fits'])
        for (i, p), domain in zip(cribs[13:], outcome['holdout_domains']):
            self.assertIn(p, domain)
        self.assertEqual(result['global_ranks'], [18, 18])
        mask, _ = forced_mask(ciphertext, cribs, PRIMARY, CONVENTIONS[convention])
        self.assertEqual(mask, truth)

    def test_dual_predictions_match_exhaustive_binary_key_sums(self):
        periods = (2, 3)
        full = design(periods, range(1, 7))
        observed = [full[0], full[2], full[3]]
        values = [1, 0, 1]
        feasible = [key for key in product(range(2), repeat=5)
                    if all(sum(a*b for a, b in zip(row, key)) % 2 == v for row, v in zip(observed, values))]
        self.assertTrue(feasible)
        for target in full:
            possible = {sum(a*b for a, b in zip(target, key)) % 2 for key in feasible}
            weights = dual_weights(observed, target, 2)
            predicted = {0, 1} if weights is None else {sum(a*b for a, b in zip(weights, values)) % 2}
            self.assertEqual(predicted, possible)
        self.assertEqual(fit(full, [0]*6, 2)[0], 4)

    def test_primary_holdout_identity_before_modular_reduction(self):
        positive = design(PRIMARY, range(29, 35))
        negative = design(PRIMARY, range(22, 27))
        combined = [sum(row[j] for row in positive)-sum(row[j] for row in negative)
                    for j in range(sum(PRIMARY))]
        self.assertEqual(combined, design(PRIMARY, [69])[0])
