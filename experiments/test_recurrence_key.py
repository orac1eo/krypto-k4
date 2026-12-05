import unittest

from recurrence_key import equations, local_coefficients
from hill_cribs import solve


class RecurrenceKeyTests(unittest.TestCase):
    def test_planted_ciphertext_feedback(self):
        cipher = {i: (i * i + 3 * i + 5) % 26 for i in range(1, 98)}
        key = {1: 7, 2: 19}
        for i in range(3, 98):
            key[i] = (11 + 3 * key[i - 1] + 2 * key[i - 2] + 7 * cipher[i - 1]) % 26
        known = {i: key[i] for i in list(range(22, 35)) + list(range(64, 75))}
        recovered = local_coefficients(known, 2, cipher)
        self.assertIsNotNone(recovered)
        for row in equations(known, 2, cipher):
            self.assertEqual(sum(x * y for x, y in zip(row[:-1], recovered)) % 26, row[-1])

    def test_composite_modulus_requires_both_factors(self):
        self.assertIsNone(solve([[2, 1]], 1, 2))
        self.assertEqual(solve([[2, 1]], 1, 13), (1, [7]))
