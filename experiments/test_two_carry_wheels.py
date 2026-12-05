import unittest
from itertools import product
from random import Random
from string import ascii_uppercase

from independent_wheels import components_for
from two_carry_wheels import complete_alphabets, decode, injective, kernel_vectors, model, scan


class TwoCarryTests(unittest.TestCase):
    def test_crt_kernel_against_exhaustive_modulo_26(self):
        for rows in ([], [(2, 4, 6)], [(13, 0, 0), (0, 2, 0)], [(1, 3, 5), (7, 9, 11)]):
            binary = list(kernel_vectors(rows, 2))
            thirteen = list(kernel_vectors(rows, 13))
            combined = {tuple((v + 13 * ((u - v) % 2)) % 26 for u, v in zip(x, y))
                        for x, y in product(binary, thirteen)}
            expected = {v for v in product(range(26), repeat=3)
                        if all(sum(a * b for a, b in zip(row, v)) % 26 == 0 for row in rows)}
            self.assertEqual(combined, expected)

    def test_planted_two_counters(self):
        rng = Random(15013)
        plain = ''.join(rng.sample(ascii_uppercase, 26))
        cipher = ''.join(rng.sample(ascii_uppercase, 26))
        truth = ascii_uppercase * 4
        q, r, a, b, d, c = 2, 3, 5, 7, 9, 11
        state = c
        encoded = []
        for i, letter in enumerate(truth):
            if i:
                state += a + (b if i % q == 0 else 0) + (d if i % r == 0 else 0)
            encoded.append(cipher[(plain.index(letter) + state) % 26])
        encoded = ''.join(encoded)
        cribs = list(enumerate(truth, 1))
        components, cycles = model(components_for(encoded, cribs), q, r)
        self.assertTrue(all(sum(x * y for x, y in zip(row, (a, b, d))) % 26 == 0 for row in cycles))
        self.assertTrue(injective(components, (a, b, d)))
        alphabets = complete_alphabets(components, (a, b, d))
        self.assertIsNotNone(alphabets)
        self.assertEqual(decode(encoded, (q, r, a, b, d), alphabets), truth)
        _, survivors = scan(encoded, cribs, maximum_period=3)
        self.assertIn((q, r, a, b, d), survivors)
