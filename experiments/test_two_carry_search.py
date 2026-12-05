import unittest
from string import ascii_uppercase

from two_carry_controls import encode
from two_carry_search import UNITS, optimize, representative


class TwoCarrySearchTests(unittest.TestCase):
    def test_search_preserves_cribs_and_roundtrip(self):
        truth = 'THEQUICKBROWNFOXJUMPSOVERTHELAZYDOG' * 3
        alphabets = ascii_uppercase, ascii_uppercase[::-1]
        setting = 3, 7, 5, 7, 9
        ciphertext = encode(truth, alphabets, setting)
        cribs = [(i, truth[i-1]) for i in list(range(22, 35)) + list(range(64, 75))]
        result = optimize(ciphertext, cribs, setting, alphabets, seed=16, restarts=1, proposals=50)
        self.assertEqual(encode(result['reading'], result['alphabets'], setting), ciphertext)
        self.assertTrue(all(result['reading'][i-1] == p for i, p in cribs))
        for side, letters in enumerate(({p for _, p in cribs}, {ciphertext[i-1] for i, _ in cribs})):
            self.assertTrue(all(result['alphabets'][side].index(c) == alphabets[side].index(c) for c in letters))

    def test_unit_orbit_preserves_ciphertext(self):
        truth = 'TESTINGTHEALPHABETWHEELS'
        alphabets = ascii_uppercase, ascii_uppercase[::-1]
        setting = 3, 7, 5, 7, 9
        expected = encode(truth, alphabets, setting)
        for unit in UNITS:
            transformed = []
            for alphabet in alphabets:
                row = [''] * 26
                for rank, letter in enumerate(alphabet):
                    row[rank * unit % 26] = letter
                transformed.append(''.join(row))
            scaled = (*setting[:2], *(x * unit % 26 for x in setting[2:]))
            self.assertEqual(encode(truth, transformed, scaled), expected)
            self.assertEqual(representative(setting), representative(scaled))
