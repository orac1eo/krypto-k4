import unittest
from itertools import product

from morse_pulses import signal
from morse_selectors import MorseText, completed_windows, conflict_edges, fits


class MorseSelectorTests(unittest.TestCase):
    def test_terminal_marks_and_gaps(self):
        self.assertEqual(signal([".-", "."]), "._---___.")
        self.assertEqual(signal([".-", "."], [7]), "._---_______.")
        with self.assertRaises(ValueError):
            signal([".-", "."], [2])

    def test_substrings_and_marginals_against_transmitted_texts(self):
        groups = (".", "-")
        grammar = MorseText(groups, (3,))
        strings = set()
        for symbols in product(groups, repeat=4):
            tape = signal(symbols) + "___"
            strings.update(tape[i:i + 7] for i in range(len(tape) - 6))
        self.assertEqual(set(grammar.windows(7)), strings)
        for mask in product((None, "-", ".", "_"), repeat=3):
            template = [mask[0], None, None, mask[1], None, None, mask[2]]
            matching = [w for w in strings if all(s is None or w[i] == s for i, s in enumerate(template))]
            expected = [set(column) for column in zip(*matching)] if matching else None
            self.assertEqual(grammar.domains(template), expected)

    def test_pair_conflicts_against_binary_substitutions(self):
        pairs = [("A", "X"), ("A", "Y"), ("B", "X"), ("B", "Y")]
        edges = conflict_edges(pairs)
        for pattern in product(range(3), repeat=4):
            direct = any(all(tables[s]["AB".index(p)] == c for (p, c), s in zip(pairs, pattern))
                         for tables in product(("XY", "YX"), repeat=3))
            self.assertEqual(fits(pattern, edges), direct)

    def test_crib_pair_intersection_matches_literal_windows(self):
        source = "._---___.___" * 10
        first, second = source[21:34], source[63:74]
        target = {(first, second)}
        expected = set()
        for label, tape in (("forward", source), ("reverse", source[::-1])):
            for start in range(len(tape) - 96):
                w = tape[start:start + 97]
                if (w[21:34], w[63:74]) in target:
                    expected.add((label, start, w))
        self.assertIn(("forward", 0, source[:97]), expected)
        self.assertEqual(set(completed_windows(source, target)), expected)
