import unittest
from itertools import product
from random import Random

from field_factorization import PrimeFactor
from hill_cribs import solve


class PrimeFactorTests(unittest.TestCase):
    def test_exhaustive_binary_rhs_and_target_predictions(self):
        rows = [[1, 1, 0], [0, 1, 1], [1, 0, 1]]
        factor = PrimeFactor(rows, 2)
        for rhs in product(range(2), repeat=3):
            keys = [key for key in product(range(2), repeat=3)
                    if tuple(sum(a*b for a, b in zip(row, key)) % 2 for row in rows) == rhs]
            self.assertEqual(factor.consistent(rhs), bool(keys))
            solution = factor.solve(rhs)
            self.assertEqual(solution is not None, bool(keys))
            if not keys:
                continue
            self.assertIn(tuple(solution), keys)
            for target in product(range(2), repeat=3):
                possible = {sum(a*b for a, b in zip(target, key)) % 2 for key in keys}
                weights = factor.weights(target)
                predicted = {0, 1} if weights is None else {sum(a*b for a, b in zip(weights, rhs)) % 2}
                self.assertEqual(predicted, possible)

    def test_random_rectangular_transform_and_reference_solver(self):
        rng = Random(43013)
        for prime in (2, 13):
            for height, width in ((1, 4), (4, 1), (5, 7), (8, 5)):
                for _ in range(8):
                    rows = [[rng.randrange(prime) for _ in range(width)] for _ in range(height)]
                    factor = PrimeFactor(rows, prime)
                    for transformed, reduced in zip(factor.transform, factor.reduced):
                        self.assertEqual(tuple(sum(transformed[i]*rows[i][j] for i in range(height)) % prime
                                               for j in range(width)), reduced)
                    for _ in range(5):
                        target = [rng.randrange(prime) for _ in range(width)]
                        weights = factor.weights(target)
                        dual = solve([[row[j] for row in rows] + [target[j]] for j in range(width)], height, prime)
                        self.assertEqual(weights is None, dual is None)
                        if weights is not None:
                            self.assertEqual([sum(weights[i]*rows[i][j] for i in range(height)) % prime
                                              for j in range(width)], target)
                        rhs = [rng.randrange(prime) for _ in rows]
                        reference = solve([r+[v] for r, v in zip(rows, rhs)], width, prime)
                        self.assertEqual(factor.solve(rhs) is None, reference is None)
                        if reference is not None:
                            self.assertEqual(factor.rank, reference[0])
                            key = factor.solve(rhs)
                            self.assertEqual([sum(a*b for a,b in zip(r,key)) % prime for r in rows], rhs)

    def test_invalid_modulus_and_shapes(self):
        for p in (0, 1, 4, 26):
            with self.assertRaises(ValueError): PrimeFactor([[1]], p)
        for rows in ([], [[]], [[1], [1, 2]]):
            with self.assertRaises(ValueError): PrimeFactor(rows, 2)
