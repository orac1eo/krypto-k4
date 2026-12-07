import unittest
from itertools import cycle, product

from periodic_key_sums import design
from periodic_word_keys import component_checks, field_streams, match_words, signature, word_catalogues
from periods import ALPHABETS


class PeriodicWordKeyTests(unittest.TestCase):
    def test_word_join_matches_independent_encryption_and_exhaustive_keys(self):
        periods = (4, 6)
        catalogues = word_catalogues(['MATH', 'TEST', 'PLAN', 'SECRET', 'PUBLIC', 'CIPHER'], periods)
        first = tuple(ALPHABETS['A-Z'].index(c) for c in 'MATH')
        second = tuple(ALPHABETS['KRYPTOS'].index(c) for c in 'SECRET')
        first, second = first[1:]+first[:1], second[3:]+second[:3]
        wheels = [cycle(first), cycle(second)]
        stream = tuple(sum(next(wheel) for wheel in wheels) % 26 for _ in range(97))
        _, actual = match_words(stream, periods, catalogues)
        expected = set()
        for keys in product(catalogues[4], catalogues[6]):
            wheels = [cycle(key) for key in keys]
            if tuple(sum(next(wheel) for wheel in wheels) % 26 for _ in range(97)) == stream:
                expected.add(keys)
        self.assertEqual(set(actual), expected)
        self.assertIn((first, second), expected)
        checks = component_checks(periods, len(stream))
        base = [signature(key, check) for key, check in zip((first, second), checks)]
        for transfer in product(range(26), repeat=2):
            left = tuple((value+transfer[i % 2]) % 26 for i, value in enumerate(first))
            right = tuple((value-transfer[i % 2]) % 26 for i, value in enumerate(second))
            self.assertEqual([signature(key, check) for key, check in zip((left, right), checks)], base)

    def test_distinct_stream_space_removes_key_gauges(self):
        full = design((2, 3), range(1, 7))
        observed = [full[0], full[2]]
        values = [1, 0]
        expected = set()
        for key in product(range(2), repeat=5):
            if all(sum(a*b for a, b in zip(row, key)) % 2 == v for row, v in zip(observed, values)):
                expected.add(tuple(sum(a*b for a, b in zip(row, key)) % 2 for row in full))
        actual = field_streams(observed, values, full, 2)
        self.assertEqual(len(actual), len(set(actual)))
        self.assertEqual(set(actual), expected)
