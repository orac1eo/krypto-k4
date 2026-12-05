import unittest
from random import Random

from hill_cribs import equations, scan, solve
from periods import ALPHABETS, DEFAULT_INPUT, read_cribs


class HillCribTests(unittest.TestCase):
    def test_planted_invertible_affine_maps(self):
        rng = Random(12004)
        for size in (2, 3, 4):
            for offset in range(size):
                for pa in ALPHABETS.values():
                    for ca in ALPHABETS.values():
                        matrix = [[(1 if i == j else rng.randrange(26) if j > i else 0)
                                   for j in range(size)] for i in range(size)]
                        bias = [rng.randrange(26) for _ in range(size)]
                        cipher = ''.join(rng.choice(ca) for _ in range(97))
                        cribs = []
                        for start in range(offset, 98 - size, size):
                            values = [ca.index(c) for c in cipher[start:start + size]]
                            for i in range(size):
                                p = pa[(sum(a * b for a, b in zip(matrix[i], values)) + bias[i]) % 26]
                                cribs.append((start + i + 1, p))
                        groups = equations(cipher, cribs, size, offset, pa, ca, True)
                        for prime in (2, 13):
                            for row, constraints in enumerate(groups):
                                result = solve(constraints, size + 1, prime)
                                self.assertIsNotNone(result)
                                rank, solution = result
                                self.assertEqual(rank, size + 1)
                                self.assertEqual(solution, [v % prime for v in matrix[row] + [bias[row]]])

    def test_k4_all_settings_conflict_in_parity(self):
        text, cribs = read_cribs(DEFAULT_INPUT)
        results = list(scan(text, cribs))
        self.assertEqual(len(results), 72)
        self.assertTrue(all(conflict == 2 for _, conflict, _ in results))

    def test_inconsistent_system(self):
        self.assertIsNone(solve([[1, 0], [1, 1]], 1, 2))
