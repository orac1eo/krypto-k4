import unittest
from random import Random

from missing_cell_controls import constraint_sets, fit_counts
from missing_route_cell import search


class MissingCellControlsTests(unittest.TestCase):
    def test_batched_counts_against_literal_search(self):
        rng = Random(11022)
        letters = 'AABCDDAZ'
        texts = [''.join(rng.sample(letters, len(letters))) for _ in range(8)]
        cribs = [(1, 'A'), (2, 'B'), (5, 'A'), (6, 'D')]
        exact = [search(t, cribs, 4)[0] for t in texts]
        for period in range(1, 5):
            settings = constraint_sets(len(letters), cribs, period)
            self.assertEqual(fit_counts(texts, settings), [row[period] for row in exact])
