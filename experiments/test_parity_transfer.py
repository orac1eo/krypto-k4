import unittest
from itertools import product
from random import Random
from string import ascii_uppercase

from fractionation import SYMBOLS, transform
from parity_transfer import satisfiable, single_exceptions, split_fit, trifid_formula


class ParityTests(unittest.TestCase):
    def test_dpll_against_brute_force(self):
        rng = Random(6007)
        assignments = list(product((False, True), repeat=5))
        for _ in range(80):
            clauses = [tuple(rng.choice((-1, 1)) * rng.randint(1, 5)
                             for _ in range(rng.randint(0, 4))) for _ in range(rng.randint(1, 18))]
            brute = any(all(any(row[abs(lit) - 1] == (lit > 0) for lit in clause)
                            for clause in clauses) for row in assignments)
            self.assertEqual(satisfiable(clauses, range(1, 6)), brute)

    def test_planted_cubes_with_a_plaintext_color(self):
        rng = Random(27061)
        p, c = ("".join(rng.sample(SYMBOLS, 27)) for _ in range(2))
        for reverse in (False, True):
            plain = cipher = ""
            for size in [3] * 32 + [1]:
                start = len(plain) + 1
                while True:
                    block = "".join(rng.choices(ascii_uppercase, k=size))
                    out = transform(block, p, c, 3, reverse)
                    if "#" not in out and all((ord(x) - ord(y) - start - i) % 2 == 0
                                              for i, (x, y) in enumerate(zip(block, out))):
                        break
                plain += block
                cipher += out
            self.assertTrue(satisfiable(*trifid_formula(cipher, list(enumerate(plain, 1)), 3, reverse)))

    def test_one_inconsistent_hidden_bit(self):
        text, cribs = "AAA", [(1, "E"), (3, "E")]
        self.assertFalse(satisfiable(*trifid_formula(text, cribs, 1)))
        self.assertEqual(single_exceptions(text, cribs, 1, False), [2])

    def test_planted_split_tables(self):
        rng = Random(1313)
        rows = rng.sample(ascii_uppercase, 26)
        shifts = [rng.randrange(13) for _ in range(8)]
        plain = "".join(rng.choices(ascii_uppercase, k=97))
        for adjacent in (False, True):
            text = []
            for i, x in enumerate(plain, 1):
                row, col = divmod(rows.index(x), 13)
                parity = row ^ (i % 2)
                col = (col + shifts[i % len(shifts)]) % 13
                n = 2 * col + parity if adjacent else col + 13 * ((col % 2) ^ parity)
                text.append(ascii_uppercase[n])
            obs = list(enumerate(plain, 1))
            self.assertTrue(split_fit(text, obs, len(shifts), adjacent))
            # Reverse only the parity of the first cipher symbol. The
            # plaintext at that position also occurs elsewhere.
            self.assertGreater(plain.count(plain[0]), 1)
            text[0] = ascii_uppercase[ascii_uppercase.index(text[0]) ^ 1]
            self.assertFalse(split_fit(text, obs, len(shifts), adjacent))
