import unittest
from string import ascii_uppercase

from lexical_refinement import refine
from two_carry_controls import encode


class ConstantScore:
    def score(self, text):
        return 0.0


class MatchScore:
    def __init__(self, truth):
        self.truth = truth

    def score(self, text):
        return sum(a == b for a, b in zip(text, self.truth))


class LexicalRefinementTests(unittest.TestCase):
    def fixture(self):
        truth = ascii_uppercase * 4
        alphabets = (ascii_uppercase, ascii_uppercase[::-1])
        setting = (3, 7, 5, 7, 9)
        ciphertext = encode(truth, alphabets, setting)
        cribs = [(i, truth[i-1]) for i in range(1, 9)]
        return truth, alphabets, setting, ciphertext, cribs

    def test_ties_preserve_current_state_and_stop(self):
        _, alphabets, setting, ciphertext, cribs = self.fixture()
        result = refine(ciphertext, cribs, setting, alphabets, ConstantScore())
        self.assertEqual(result['alphabets'], alphabets)
        self.assertEqual(result['accepted_steps'], 0)
        self.assertEqual(result['stop'], 'local optimum')

    def test_multiple_improving_moves_restore_planted_text(self):
        truth, alphabets, setting, ciphertext, cribs = self.fixture()
        altered = list(alphabets[0])
        altered[8], altered[9] = altered[9], altered[8]
        altered[10], altered[11] = altered[11], altered[10]
        result = refine(ciphertext, cribs, setting, (''.join(altered), alphabets[1]), MatchScore(truth))
        self.assertEqual(result['reading'], truth)
        self.assertGreaterEqual(result['accepted_steps'], 2)
        values = [row['score'] for row in result['trajectory']]
        self.assertTrue(all(b > a for a, b in zip(values, values[1:])))
        self.assertEqual(encode(result['reading'], result['alphabets'], setting), ciphertext)
