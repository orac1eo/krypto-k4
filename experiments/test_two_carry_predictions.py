import unittest
from itertools import permutations, product
from string import ascii_uppercase

from two_carry_predictions import allowed_letters
from two_carry_wheels import decode


class CompletionSupportsTest(unittest.TestCase):
    def test_supports_match_all_completions_with_two_free_letters(self):
        plain = ascii_uppercase
        cipher = ascii_uppercase[::-1]
        observed_plain = set(plain) - {'C', 'T'}
        observed_cipher = set(cipher) - {'B', 'Z'}
        ciphertext = 'AZBTCZOBZ'
        setting = (3, 5, 7, 2, 9)
        expected = [set() for _ in ciphertext]
        for pfree, cfree in product(permutations('CT'), permutations('BZ')):
            pvalues, cvalues = iter(pfree), iter(cfree)
            p = ''.join(letter if letter in observed_plain else next(pvalues) for letter in plain)
            c = ''.join(letter if letter in observed_cipher else next(cvalues) for letter in cipher)
            for support, letter in zip(expected, decode(ciphertext, setting, (p, c))):
                support.add(letter)
        actual = allowed_letters(ciphertext, setting, (plain, cipher), observed_plain, observed_cipher)
        self.assertEqual(actual, expected)
