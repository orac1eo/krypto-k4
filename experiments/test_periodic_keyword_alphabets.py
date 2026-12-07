import unittest
from itertools import product
from string import ascii_uppercase

from keyword_wheels import catalogue
from periodic_keyword_alphabets import join_groups, recover
from periods import ALPHABETS


def encrypt_literal(text, plain, cipher, key, sign=1):
    rows = [cipher[key_value:] + cipher[:key_value] for key_value in key]
    return ''.join(rows[i % len(rows)][sign * plain.index(letter) % 26]
                   for i, letter in enumerate(text))


class PeriodicKeywordAlphabetTests(unittest.TestCase):
    def test_independent_alphabets_and_reversal_cover_opposite_sign(self):
        alphabets = list(catalogue(['SPHINX', 'PYRAMID']))
        plain = ''.join(dict.fromkeys('SPHINX' + ascii_uppercase))
        cipher = ''.join(dict.fromkeys('PYRAMID' + ALPHABETS['KRYPTOS']))[::-1]
        truth = (ascii_uppercase * 4)[:97]
        key = [17, 2, 25, 8, 0]
        cribs = [(i, truth[i - 1]) for i in list(range(22, 35)) + list(range(64, 75))]
        for sign in (1, -1):
            ciphertext = encrypt_literal(truth, plain, cipher, key, sign)
            expected_plain = plain if sign == 1 else plain[::-1]
            row, groups = join_groups(ciphertext, cribs, alphabets, len(key))
            self.assertIsNone(row['permutation_conflict'])
            pairs = {(a, b) for left, right in groups for a, b in product(left, right)}
            self.assertIn((alphabets.index(expected_plain), alphabets.index(cipher)), pairs)
            recovered = recover(ciphertext, cribs, expected_plain, cipher, len(key))
            self.assertEqual(recovered['reading'], truth)
            self.assertEqual(recovered['complete_key'], key if sign == 1 else [(k + 1) % 26 for k in key])

    def test_join_and_completion_counts_match_exhaustive_keys(self):
        alphabets = [ascii_uppercase, ascii_uppercase[::-1], ALPHABETS['KRYPTOS']]
        truth = 'ABRACADABRA'
        ciphertext = encrypt_literal(truth, alphabets[1], alphabets[2], [9, 14])
        cribs = [(i, truth[i - 1]) for i in (1, 3, 7)]
        for period in (1, 2):
            expected = set()
            for a, b in product(range(len(alphabets)), repeat=2):
                for key in product(range(26), repeat=period):
                    encoded = encrypt_literal(truth, alphabets[a], alphabets[b], key)
                    if all(encoded[i - 1] == ciphertext[i - 1] for i, _ in cribs):
                        expected.add((a, b, key))
            row, groups = join_groups(ciphertext, cribs, alphabets, period)
            actual = set()
            for left, right in groups:
                for a, b in product(left, right):
                    for values in product(range(26), repeat=len(row['free_slots'])):
                        key = tuple(recover(ciphertext, cribs, alphabets[a], alphabets[b], period, values)['complete_key'])
                        actual.add((a, b, key))
            self.assertEqual(actual, expected)
