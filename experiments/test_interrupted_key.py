"""Exhaustive checks of interrupted-key resets, plaintext domains and costs."""

import unittest
from itertools import product

from interrupted_key import (complete_keys, controls, live_phases, minimum_unseen,
                             overlapping_keys, window_histogram)


def walks(length, size, initial):
    paths = [(initial,)]
    for _ in range(1, size):
        paths = [path + (phase,) for path in paths
                 for phase in range(length) if phase == 0 or phase == path[-1] + 1]
    return paths


class InterruptedKeyTests(unittest.TestCase):
    def test_published_and_planted_controls(self):
        controls()

    def test_independent_crib_placements(self):
        # The crib layouts deliberately allow all 26 ranks for the first slot.
        # Compare their restriction to two symbols against explicit key walks.
        length = 3
        layouts = [path for start in range(length) for path in walks(length, 3, start)]
        keys = list(product(range(2), repeat=length))
        words = {key: {tuple(key[j] for j in path) for path in layouts} for key in keys}
        for a, b in product(product(range(2), repeat=3), repeat=2):
            partial = overlapping_keys(a, b, length)
            actual = {k for k in keys if any(all(r in (-1, x) for r, x in zip(pattern, k))
                                             for pattern in partial)}
            self.assertEqual(actual, {k for k in keys if a in words[k] and b in words[k]})
        self.assertIn((0, 1, 0), complete_keys([(1, 0), (2, 1), (5, 0)], length))

    def test_live_phases_and_shortest_paths(self):
        key = (1, 0, 2)
        ct = "CBACABCA"
        observed = [(2, 0), (6, 1)]
        paths = [p for p in walks(len(key), len(ct), 0)
                 if all(key[p[i - 1]] == r for i, r in observed)]
        live = live_phases(len(ct), observed, key)
        expected = [sum(1 << j for j in set(column)) for column in zip(*paths)]
        self.assertEqual(live, expected)
        seen = {"ZZB", "AZB", "BZA", "AYC"}
        def count_absent(path):
            plain = "".join(chr(65 + (65 + key[i] - ord(c)) % 26) for c, i in zip(ct, path))
            return sum(plain[i:i + 3] not in seen for i in range(len(plain) - 2))
        costs = set(map(count_absent, paths))
        self.assertGreater(len(costs), 1)
        self.assertEqual(minimum_unseen(ct, key, ("A-Z", "A-Z", 1), live, seen),
                         min(costs))
        self.assertEqual(live_phases(3, [(1, 2)], key), [])

    def test_sliding_trigram_counts(self):
        self.assertEqual(window_histogram("AAABAAA", {"AAA"}, 5), {2: 2, 3: 1})
        book = "ABCDEFFEDCBABCDEFGFEDCBA"
        seen = {"BCD", "CBA", "GFE", "ABD", "DXX", "BAA"}
        counts = {}
        for i in range(len(book) - 12 + 1):
            text = book[i:i + 3] + "XX" + book[i + 5:i + 8] + "AA" + book[i + 10:i + 12]
            n = sum(text[j:j + 3] not in seen for j in range(10))
            counts[n] = counts.get(n, 0) + 1
        self.assertEqual(window_histogram(book, seen, 12, [(3, "XX"), (8, "AA")]), counts)


if __name__ == "__main__":
    unittest.main()
