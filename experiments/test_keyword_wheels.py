import unittest
from itertools import product
from string import ascii_uppercase

from keyword_wheels import catalogue, join
from periods import ALPHABETS


def literal_encrypt(text, plain, cipher, setting, constant):
    q, r, a, b, d = setting
    state = constant
    output = []
    for i, letter in enumerate(text):
        if i:
            state += a + (b if i % q == 0 else 0) + (d if i % r == 0 else 0)
        output.append(cipher[(plain.index(letter) + state) % 26])
    return ''.join(output)


class KeywordWheelTests(unittest.TestCase):
    def test_planted_distinct_keyword_alphabets_with_reversal_and_constant(self):
        plain = ''.join(dict.fromkeys('PALIMPSEST' + ALPHABETS['KRYPTOS']))[::-1]
        cipher = ''.join(dict.fromkeys('ABSCISSA' + ascii_uppercase))
        setting, constant = (3, 7, 5, 7, 9), 17
        truth = ascii_uppercase * 4
        ciphertext = literal_encrypt(truth, plain, cipher, setting, constant)
        result = join(ciphertext, list(enumerate(truth, 1)), [setting], catalogue([]))
        match = [row for row in result['witnesses']
                 if row['plain_alphabet'] == plain and row['cipher_alphabet'] == cipher]
        self.assertEqual(len(match), 1)
        self.assertEqual(match[0]['constant'], constant)
        self.assertEqual(match[0]['reading'], truth)

    def test_join_matches_exhaustive_small_catalogue(self):
        alphabets = [ascii_uppercase, ascii_uppercase[::-1], ALPHABETS['KRYPTOS'], ALPHABETS['KRYPTOS'][::-1]]
        settings = [(2, 3, 1, 4, 7), (3, 5, 2, 8, 6), (2, 2, 0, 0, 0)]
        truth = 'ABACABADABRA'
        ciphertext = literal_encrypt(truth, alphabets[0], alphabets[2], settings[0], 11)
        cribs = [(1, truth[0]), (3, truth[2]), (6, truth[5]), (10, truth[9])]
        expected = set()
        for setting, plain, cipher, constant in product(settings, alphabets, alphabets, range(26)):
            encrypted = literal_encrypt(truth, plain, cipher, setting, constant)
            if all(encrypted[i-1] == ciphertext[i-1] for i, _ in cribs):
                expected.add((setting, plain, cipher, constant))
        result = join(ciphertext, cribs, settings, alphabets)
        actual = {(row['setting'], row['plain_alphabet'], row['cipher_alphabet'], row['constant'])
                  for row in result['witnesses']}
        self.assertEqual(actual, expected)
