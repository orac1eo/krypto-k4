"""Small controls for Morse-selected permutation tables."""

import unittest
from itertools import product
from random import Random
from string import ascii_uppercase

from english_model import trigram_table
from language_controls import overlay, score
from morse_k3_recovery import (STATES, encrypt, inventory_counts, search,
                               shuffle_hidden, slots_and_anchors)


class MorseRecoveryTests(unittest.TestCase):
    def test_scores_against_exhaustive_remaining_keys(self):
        tape = ''.join(s * 24 for s in STATES) + '._--_..--'
        plaintext = ascii_uppercase[:24] * 3 + 'YYZYZZYYZ'
        tables = [ascii_uppercase[i:] + ascii_uppercase[:i] for i in (0, 3, 7)]
        ciphertext = encrypt(plaintext, tape, tables)
        cribs = list(enumerate(plaintext[:72], 1))
        scores = []
        for flips in product((False, True), repeat=3):
            maps = [t.translate(str.maketrans('YZ', 'ZY')) if flip else t
                    for t, flip in zip(tables, flips)]
            candidate = ''.join(maps[STATES.index(s)][ord(c) - 65] for s, c in zip(tape, ciphertext))
            scores.append(score(candidate, list(range(70, len(tape) - 2)), trigram_table()))
        best, result, recovered = search(ciphertext, tape, cribs, 300)
        self.assertEqual(best, max(scores))
        self.assertEqual(encrypt(result, tape, recovered), ciphertext)
        with self.assertRaises(ValueError):
            slots_and_anchors('AB', '__', [(1, 'A'), (2, 'A')])

    def test_matched_inventory_controls(self):
        text, tape = 'AABBCCDD', '._--_..-'
        cribs = [(1, 'A'), (5, 'C')]
        shuffled = shuffle_hidden(text, tape, cribs, Random(91))
        for pos, _ in cribs:
            self.assertEqual(text[pos - 1], shuffled[pos - 1])
        for state in STATES:
            sites = [i for i, char in enumerate(tape) if char == state]
            self.assertEqual(sorted(text[i] for i in sites), sorted(shuffled[i] for i in sites))
        book = 'ABBCDEEEAABCDDDE'
        target = [2, 3, 2]
        expected = []
        for i in range(len(book) - len(tape) + 1):
            reading = overlay(book[i:i + len(tape)], cribs)
            expected.append([len({c for c, s in zip(reading, tape) if s == state}) for state in STATES])
        counts = inventory_counts(book, tape, cribs, target)
        self.assertEqual(counts['exact vector'], expected.count(target))
        self.assertEqual(counts['windows'], len(expected))
        self.assertEqual(counts['sum at least K4'], sum(sum(vec) >= sum(target) for vec in expected))
        self.assertEqual(counts['all at least K4'], sum(all(a >= b for a, b in zip(vec, target))
                                                       for vec in expected))
