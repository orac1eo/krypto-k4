import unittest
from random import Random

from fractionation import CELLS, SYMBOLS, coordinate_classes, transform
from keyed_cube import constraints, feasible


class FixedCubeTests(unittest.TestCase):
    def test_complete_text_against_direct_coordinate_readout(self):
        rng = Random(607)
        indexed = "".join(chr(65 + i) for i in range(27))
        for _ in range(10):
            p, c, wrong = ("".join(rng.sample(SYMBOLS, 27)) for _ in range(3))
            plain = "".join(rng.choices(SYMBOLS, k=60))
            period = rng.randrange(3, 15)
            cipher = transform(plain, p, c, period)
            sides = coordinate_classes(cipher, list(enumerate(plain, 1)), period)
            for side, true_key in enumerate((p, c)):
                plan = constraints(sides, side)
                for fixed in (true_key, wrong):
                    ranks = tuple(d for ch in SYMBOLS for d in CELLS[fixed.index(ch)])
                    known, other = (plain, cipher) if side == 0 else (cipher, plain)
                    cells = transform(known, fixed, indexed, period, reverse=bool(side))
                    pairs = set(zip(cells, other))
                    possible = len(pairs) == len(set(cells)) == len(set(other))
                    self.assertEqual(feasible(ranks, plan), possible)
