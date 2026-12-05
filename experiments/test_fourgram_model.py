import math
import unittest
from unittest.mock import patch

from fourgram_model import fourgram_counts, fourgram_table, score


class FourgramTests(unittest.TestCase):
    def test_counts_and_conditional_normalization(self):
        counts = fourgram_counts()
        self.assertEqual(len(counts), 26**3)
        self.assertTrue(all(len(row) == 26 for row in counts))
        self.assertEqual(sum(map(sum, counts)), 1947758)
        weights = fourgram_table()
        for index in (0, 1, 123, 15999, 17575):
            row = counts[index]
            probabilities = [(n + 0.5) / (sum(row) + 13) for n in row]
            self.assertAlmostEqual(sum(probabilities), 1)
            expected = [round(1000 * math.log(p)) for p in probabilities]
            self.assertEqual(list(weights[index*26:(index+1)*26]), expected)

    def test_only_windows_touching_unknown_positions_contribute(self):
        # ABCDE has windows ABCD and BCDE. Position 0 affects only ABCD.
        table = [0] * 26**4
        table[((0*26+1)*26+2)*26+3] = 7
        table[((1*26+2)*26+3)*26+4] = 11
        with patch('fourgram_model.fourgram_table', return_value=table):
            self.assertEqual(score('ABCDE', {1, 2, 3, 4}), 7)
            self.assertEqual(score('ABCDE', {0, 1, 2, 3}), 11)
            self.assertEqual(score('ABCDE', {0, 1, 2, 3, 4}), 0)
            self.assertEqual(score('ABCDE', set()), 18)
