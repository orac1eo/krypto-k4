import unittest
from collections import Counter
from itertools import product

from morse_crib_likelihood import MorseTraffic, finite_ratio, traffic_ratio


class MorseCribLikelihoodTests(unittest.TestCase):
    def test_stationary_start_and_full_key_sum(self):
        # Enumerate literal streams of three transmitted letters. The first
        # tile contributes every possible starting unit at its stationary mass.
        tiles = {".___": 1 / 4, "._______": 1 / 12,
                 "---_.___": 1 / 2, "---_._______": 1 / 6}
        duration = sum(len(tile) * prob for tile, prob in tiles.items())
        schedules = Counter()
        for a, b, c in product(tiles, repeat=3):
            for i in range(len(a)):
                s = (a + b + c)[i:i + 7]
                schedules[s] += tiles[a] * tiles[b] * tiles[c] / duration
        self.assertAlmostEqual(sum(schedules.values()), 1)
        counts = Counter()
        for s, mass in schedules.items():
            for rows in product(("XY", "YX"), repeat=3):
                tables = dict(zip(".-_", rows))
                cipher = tables[s[0]][0] + tables[s[3]][1] + tables[s[6]][0]
                counts[cipher] += mass / 8
        model = MorseTraffic((".", "-."), (1, 2), 1 / 4)
        self.assertAlmostEqual(sum(model.stationary.values()), 1)
        for suffix, prob in model.step(model.stationary).items():
            self.assertAlmostEqual(model.stationary[suffix], prob)
        for cipher in product("XY", repeat=3):
            obs = list(zip((10, 13, 16), "ABA", cipher))
            self.assertAlmostEqual(traffic_ratio(model, obs, size=2),
                                   8 * counts["".join(cipher)])

    def test_finite_windows_cover_the_full_message(self):
        # Only the first two offsets fit a three-unit message. Observations
        # use the same table at one offset and different tables at the other.
        tapes = ("..--",)
        self.assertAlmostEqual(finite_ratio(tapes, 3, [(1, "A", "X"), (2, "A", "X")]), 13.5)
        self.assertAlmostEqual(finite_ratio(tapes, 3, [(1, "A", "X"), (2, "A", "Y")]), 0.5)
        self.assertAlmostEqual(finite_ratio(tapes, 3, [(1, "A", "X"), (2, "B", "Y")]),
                               (26 / 25 + 1) / 2)
