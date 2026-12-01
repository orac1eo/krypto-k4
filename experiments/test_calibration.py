import unittest
from itertools import combinations
from string import ascii_uppercase

from crib_benchmark import Model, decrypt, recover
from crib_coverage import smallest_supplement


class CalibrationTests(unittest.TestCase):
    def test_unique_map_and_missing_phase(self):
        identity = tuple(range(6))
        models = [
            Model(identity, order, 2, ascii_uppercase, ascii_uppercase, -1)
            for order in (True, False)
        ]
        # Alternating shifts +1, +3 applied to ABCDEF.
        ciphertext = "BEDGFI"
        result = recover(ciphertext, [(1, "A"), (2, "B")], models)
        self.assertEqual(result.fits, 2)
        self.assertEqual(result.status, "unique")
        self.assertEqual(decrypt(ciphertext, result.unique), "ABCDEF")
        partial = recover(ciphertext, [(1, "A"), (3, "C")], models)
        self.assertTrue(partial.partial)
        self.assertIsNone(partial.unique)

    def test_distinguish_functions_that_agree_on_observed_letters(self):
        identity = tuple(range(4))
        models = [
            Model(identity, True, 1, ascii_uppercase, ascii_uppercase, sign)
            for sign in (-1, 1)
        ]
        # Both functions map A to A, but send B to different letters.
        result = recover("AAAA", [(1, "A")], models)
        self.assertEqual(len(result.signatures), 2)
        self.assertEqual(result.status, "ambiguous")

    def test_supplement_is_minimal(self):
        groups = [{1, 2}, {2, 3}, {3, 4}, {1, 4}, {1, 3, 5}]
        answer = smallest_supplement([list(map(frozenset, groups))])
        self.assertTrue(all(set(answer) & g for g in groups))
        self.assertFalse(any(all(set(s) & g for g in groups)
                             for s in combinations(range(1, 6), len(answer) - 1)))
