import unittest
from itertools import cycle, product

from all_periodic_word_keys import join_words, projected_checks
from periodic_key_sums import design, fit
from periodic_word_keys import word_catalogues


class AllPeriodicWordKeyTests(unittest.TestCase):
    def test_projected_join_equals_small_pair_and_triple_enumeration(self):
        catalogues = word_catalogues(['AN', 'TO', 'AT', 'CAT', 'DOG', 'HAT', 'MATH', 'TIME'], (2, 3, 4))
        positions = [1, 2, 4, 8, 9]
        for periods in ((2, 4), (2, 3, 4)):
            candidates = [list(catalogues[p]) for p in periods]
            planted = [keys[0] for keys in candidates]
            wheels = [cycle(key) for key in planted]
            stream = [sum(next(wheel) for wheel in wheels) % 26 for _ in range(max(positions))]
            values = [stream[i-1] for i in positions]
            expected = {keys for keys in product(*candidates)
                        if all(sum(key[(i-1) % len(key)] for key in keys) % 26 == value
                               for i, value in zip(positions, values))}
            actual, _ = join_words(periods, positions, values, candidates)
            self.assertEqual(set(actual), expected)
            self.assertEqual(len(actual), len(expected))
            self.assertIn(tuple(planted), expected)

    def test_individual_projection_matches_exhaustive_binary_keys(self):
        periods = (2, 3, 4)
        rows = design(periods, [1, 2, 4, 8, 9])
        planted = (1, 0, 1, 1, 0, 1, 0, 0, 1)
        values = [sum(a*b for a, b in zip(row, planted)) % 2 for row in rows]
        solution = fit(rows, values, 2)[1]
        feasible = [key for key in product(range(2), repeat=sum(periods))
                    if all(sum(a*b for a, b in zip(row, key)) % 2 == value for row, value in zip(rows, values))]
        checks = projected_checks(rows, periods)
        start = 0
        for period, (binary, _) in zip(periods, checks):
            expected = {key[start:start+period] for key in feasible}
            actual = {key for key in product(range(2), repeat=period)
                      if all(sum(a*(b-c) for a, b, c in zip(row, key, solution[start:start+period])) % 2 == 0
                             for row in binary)}
            self.assertEqual(actual, expected)
            start += period
