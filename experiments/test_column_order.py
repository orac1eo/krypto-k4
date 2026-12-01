import unittest
from itertools import permutations, product
from math import factorial
from random import Random

from column_order import count_routes, direct_route_evidence
from periods import ALPHABETS


def brute_count(text, cribs, width, inverse, period=0, after=False):
    total = 0
    columns = [list(range(col, len(text), width)) for col in range(width)]
    for order in permutations(range(width)):
        for steps in product((1, -1), repeat=width):
            sources = [i for col in order for i in columns[col][::steps[col]]]
            positions = sources if inverse else [sources.index(i) for i in range(len(text))]
            if period:
                alpha = ALPHABETS["KRYPTOS"]
                shifts = {((positions[i - 1] if after else i - 1) % period,
                           (alpha.index(text[positions[i - 1]]) - alpha.index(p)) % 26)
                          for i, p in cribs}
                total += len({phase for phase, _ in shifts}) == len(shifts)
            else:
                pairs = {(p, text[positions[pos - 1]]) for pos, p in cribs}
                total += len({p for p, _ in pairs}) == len(pairs) == len({c for _, c in pairs})
    return total


class ColumnOrderTests(unittest.TestCase):
    def test_all_orders_and_directions(self):
        rng = Random(1331)
        for size, width in ((7, 2), (9, 3), (11, 4), (13, 5)):
            for _ in range(4):
                cipher = "".join(rng.choices("ABCDE", k=size))
                plain = rng.choices("ABCDE", k=size)
                cribs = [(i + 1, plain[i]) for i in rng.sample(range(size), 5)]
                for inverse in (False, True):
                    self.assertEqual(count_routes(cipher, cribs, width, inverse),
                                     brute_count(cipher, cribs, width, inverse))

    def test_no_observations(self):
        for inverse in (False, True):
            self.assertEqual(count_routes("ABCDEFGH", [], 4, inverse), factorial(4) * 2**4)

    def test_key_phase_in_both_route_senses(self):
        text = "XDAIQKLMZHX"
        cribs = [(1, "L"), (2, "E"), (5, "D"), (6, "T")]
        for inverse, after in product((False, True), repeat=2):
            self.assertEqual(count_routes(text, cribs, 4, inverse, 3, after),
                             brute_count(text, cribs, 4, inverse, 3, after))

    def test_witness_domains_for_one_column(self):
        count, domains, free, anchored = direct_route_evidence("ACBCA", [(1, "X"), (2, "Y")], 1)
        self.assertEqual(count, 2)
        self.assertEqual(domains[3], {"Y"})
        self.assertEqual(domains[4], {"X"})
        self.assertEqual(len(domains[2]), 24)
        self.assertEqual(free, {0: 2})
        self.assertEqual(anchored, {0: 2})

    def test_crib_parity_can_disagree_with_its_class_majority(self):
        _, _, free, anchored = direct_route_evidence("AABACA", [(1, "X")], 1)
        self.assertEqual(free, {1: 1, 2: 1})
        self.assertEqual(anchored, {3: 1, 2: 1})
