import unittest
from itertools import permutations, product
from random import Random
from string import ascii_uppercase

from east_differences import coefficient_solutions, extend
from gromark import can_pack, chain, fixed_plain_map, mixed_components


class RunningKeyTests(unittest.TestCase):
    def test_gromark_worked_example(self):
        digits = chain((2, 3, 4, 5, 2), 8)
        alphabet = "AJRXEBKSYGFPVIDOUMHQWNCLTZ"
        observations = list(zip(range(8), "THEREARE", "NFYCKBTI"))
        expected = {c: alphabet.index(c) for _, _, c in observations}
        self.assertEqual(fixed_plain_map(observations, digits, ascii_uppercase), expected)

    def test_component_packing_against_small_alphabets(self):
        rng = Random(37)
        ranks = list(permutations(range(4)))
        for _ in range(160):
            equations = [(rng.randrange(4), rng.randrange(4), rng.randrange(4))
                         for _ in range(rng.randrange(1, 9))]
            brute = any(all((c[right] - p[left]) % 4 == d for left, right, d in equations)
                        for p, c in product(ranks, ranks))
            pieces = mixed_components(equations, 4)
            self.assertEqual(pieces is not None and can_pack(pieces, 4), brute)

    def test_recurrence_fit_and_forecast(self):
        for prime in (2, 3):
            for data in product(range(prime), repeat=5):
                fits = set(coefficient_solutions(data, 2, prime))
                brute = {p for p in product(range(prime), repeat=3)
                         if extend(data[:2], p, len(data), prime) == list(data)}
                self.assertEqual(fits, brute)
