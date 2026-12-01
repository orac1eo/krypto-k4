import unittest
from itertools import product
from random import Random

from word_feedback import covers, reset_constraints, segmentable


def minimum_by_enumeration(rows, b, c, anchors):
    """Try every boundary pattern and build both substitutions directly."""
    minimum = None
    for starts in product((False, True), repeat=len(rows)):
        if any(not start and row[0] in anchors for row, start in zip(rows, starts)):
            continue
        tables = ({}, {})
        for (_, p, u, previous_p, previous_c), start in zip(rows, starts):
            value = u if start else (u - b * previous_p - c * previous_c) % 26
            table = tables[start]
            if p in table and table[p] != value:
                break
            table[p] = value
        else:
            if all(len(set(table.values())) == len(table) for table in tables):
                if minimum is None or sum(starts) < minimum:
                    minimum = sum(starts)
    return minimum


class WordFeedbackTest(unittest.TestCase):
    def test_conflict_cover_agrees_with_explicit_tables(self):
        rng = Random(83722)
        for _ in range(120):
            size = rng.randrange(2, 9)
            rows = [(i, rng.choice("ABCDE"), rng.randrange(8), rng.randrange(8), rng.randrange(8))
                    for i in range(1, size + 1)]
            b, c = rng.randrange(26), rng.randrange(26)
            anchors = {i for i in range(1, size + 1) if rng.randrange(5) == 0}
            blocked, forced = reset_constraints(rows, anchors)
            count = min((bin(v).count("1") for v in covers(rows, b, c, blocked, forced)), default=None)
            self.assertEqual(count, minimum_by_enumeration(rows, b, c, anchors))

    def test_word_filter_allows_extra_breaks_and_long_words(self):
        words = {"A", "S", "EAST"}
        self.assertTrue(segmentable("EASTA", words))
        self.assertFalse(segmentable("STNEA", words))
        self.assertTrue(segmentable("STNEAR", words))
        rows = [(i, ch, i, 0, 0) for i, ch in enumerate("EASTAX", 1)]
        blocked, _ = reset_constraints(rows, set(), short_words=words)
        self.assertFalse(blocked[0] & (1 << 5))
        self.assertTrue(blocked[3] & (1 << 5))
