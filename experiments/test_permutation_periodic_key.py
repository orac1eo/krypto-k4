import unittest
from itertools import permutations, product
from random import Random
from string import ascii_uppercase

from permutation_periodic_key import forced_duplicate, necessary_periods
from periods import DEFAULT_INPUT, read_cribs


def rotated_rows_encrypt(text, plain, cipher, key):
    rows = [cipher[offset:] + cipher[:offset] for offset in key]
    return ''.join(rows[i % len(key)][plain.index(letter)] for i, letter in enumerate(text))


class PermutationPeriodicKeyTests(unittest.TestCase):
    def test_independent_26_letter_permutation_key_plant(self):
        rng = Random(56013)
        plain = ''.join(dict.fromkeys('SPHINX' + ascii_uppercase))
        cipher = ''.join(dict.fromkeys('ALCHEMIST' + ascii_uppercase))[::-1]
        key = rng.sample(range(26), 26)
        truth = ''.join(rng.choice(ascii_uppercase) for _ in range(97))
        ciphertext = rotated_rows_encrypt(truth, plain, cipher, key)
        self.assertIsNone(forced_duplicate(ciphertext, list(enumerate(truth, 1)), 26))

    def test_small_alphabet_exhaustion_and_positive_plant(self):
        alphabets = [''.join(order) for order in permutations('ABCD')]
        keys = list(permutations(range(4)))
        negative_plain, negative_cipher = 'AABC', 'AABD'
        self.assertIsNotNone(forced_duplicate(negative_cipher, list(enumerate(negative_plain, 1)), 4))
        self.assertFalse(any(rotated_rows_encrypt(negative_plain, plain, cipher, key) == negative_cipher
                             for plain, cipher, key in product(alphabets, alphabets, keys)))
        truth, plain, cipher, key = 'ABCDABCD', 'CADB', 'BDAC', (2, 0, 3, 1)
        ciphertext = rotated_rows_encrypt(truth, plain, cipher, key)
        self.assertIsNone(forced_duplicate(ciphertext, list(enumerate(truth, 1)), 4))
        feasible = [(a, b, k) for a, b, k in product(alphabets, alphabets, keys)
                    if rotated_rows_encrypt(truth, a, b, k) == ciphertext]
        self.assertIn((plain, cipher, key), feasible)

    def test_real_certificate_uses_distinct_phases_and_identical_pairs(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        certificate = forced_duplicate(ciphertext, cribs, 26)
        self.assertEqual(certificate['positions'], [28, 66])
        self.assertEqual(certificate['plaintext_letter'], 'R')
        self.assertEqual(certificate['ciphertext_letter'], 'P')
        self.assertEqual(certificate['zero_based_phases'], [1, 13])
        self.assertEqual(certificate['separation'], 38)

    def test_gcd_bound_and_phase_bijection_are_necessary_only(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        result = necessary_periods(ciphertext, cribs)
        self.assertEqual(result['distance_gcd'], 38)
        self.assertEqual(result['positive_divisors'], [1, 2, 19, 38])
        self.assertEqual(result['remaining_necessary_periods'], [19])
        unconstrained = necessary_periods('EFGH', list(enumerate('ABCD', 1)))
        self.assertEqual(unconstrained['distance_gcd'], 0)
        self.assertIsNone(unconstrained['positive_divisors'])
        self.assertEqual(unconstrained['remaining_necessary_periods'], list(range(1, 27)))
        truth, plain, cipher, key = 'ABCDABCD', 'CADB', 'BDAC', (2, 0, 3, 1)
        encrypted = rotated_rows_encrypt(truth, plain, cipher, key)
        planted = necessary_periods(encrypted, list(enumerate(truth, 1)), 4)
        self.assertIn(4, planted['remaining_necessary_periods'])
