import unittest
from itertools import permutations, product
from random import Random

from morse_resets import additive_minimum, additive_score, exact_reorderings, permutation_score, placements


class MorseResetTests(unittest.TestCase):
    def test_extents_and_direction(self):
        lengths = (2, 1, 3)
        phases = (0, 1, 0, 0, 1, 2)
        reverse = (0, 1, 2, 0, 0, 1)
        positions = [2, 4, 5]
        for mode in ("span", "whole", "cycle"):
            expected = []
            for seq in (phases, reverse):
                if mode == "cycle":
                    expected.extend(tuple((seq * 2)[i + pos - 1] for pos in positions)
                                    for i in range(6))
                else:
                    left, right = (1, 5) if mode == "span" else (0, 6)
                    expected.extend(tuple(seq[i + pos - 1 - left] for pos in positions)
                                    for i in range(len(seq) - (right - left) + 1))
            self.assertEqual(list(placements(lengths, positions, mode, 6)), expected)

    def test_permutation_likelihood_against_all_tables(self):
        rng = Random(918)
        tables = list(permutations(range(3)))
        for _ in range(48):
            phases = [rng.randrange(2) for _ in range(7)]
            pairs = [(rng.randrange(3), rng.randrange(3)) for _ in phases]
            n_train = n_both = 0
            for keys in product(tables, repeat=2):
                matches = [keys[q][p] == c for q, (p, c) in zip(phases, pairs)]
                n_train += all(matches[:4])
                n_both += all(matches)
            result = permutation_score(phases, pairs[:4], pairs[4:], 3)
            if not n_train:
                self.assertIsNone(result)
                continue
            self.assertAlmostEqual(result[2], 3**4 * n_train / 36)
            self.assertAlmostEqual(result[3], 3**7 * n_both / 36)

    def test_free_training_phase_against_direct_reset_walks(self):
        for length in range(1, 5):
            for ranks in product(range(2), repeat=length):
                for limit in range(1, length + 1):
                    fits = False
                    for key in product(range(2), repeat=limit):
                        reachable = {j for j, x in enumerate(key) if x == ranks[0]}
                        for value in ranks[1:]:
                            reachable = {k for j in reachable for k in (0, j + 1)
                                         if k < limit and key[k] == value}
                        fits |= bool(reachable)
                    if fits:
                        self.assertEqual(additive_minimum(ranks), limit)
                        break

    def test_unseen_heldout_phase_can_still_conflict(self):
        self.assertEqual(additive_score((0, 1, 1), (2, 3, 4), 1), (0, 0, False))
        self.assertEqual(additive_score((0, 1, 1), (2, 3, 3), 1), (0, 0, True))
        self.assertEqual(additive_score((0, 0, 1, 0), (2, 2, 4, 2), 2), (1, 0, True))

    def test_reordering_probabilities_count_labelled_orders(self):
        lengths = (1, 1, 2, 3)
        positions = (1, 2, 3, 5, 7, 9)
        pairs = tuple(("A", c) for c in "AABBAA")
        labelled_fits = 0
        for order in permutations(lengths):
            for phases in placements(order, positions, "cycle", 9):
                keys = {}
                if all(keys.setdefault(q, b) == b for q, (_, b) in zip(phases, pairs)):
                    labelled_fits += 1
                    break
        fits, total = exact_reorderings(lengths, positions, pairs[:3], pairs[3:], 9)
        self.assertLess(0, labelled_fits)
        self.assertLess(labelled_fits, 24)
        self.assertEqual(24 * fits, labelled_fits * total)
