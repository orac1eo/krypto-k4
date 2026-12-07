import unittest
from math import comb
from string import ascii_uppercase

from lexical_neighbors import neighbors
from two_carry_controls import encode
from two_carry_wheels import decode


class LexicalNeighborTests(unittest.TestCase):
    def test_complete_single_swap_neighborhood_preserves_observed_ranks(self):
        alphabets = ascii_uppercase, ascii_uppercase[::-1]
        observed = (set('ABC'), set('XYZW'))
        found = list(neighbors(alphabets, observed))
        self.assertEqual(len(found), 1 + comb(23, 2) + comb(22, 2))
        self.assertEqual(len({rows for rows, _ in found}), len(found))
        for rows, move in found:
            for side in (0, 1):
                self.assertEqual(sorted(rows[side]), list(ascii_uppercase))
                self.assertTrue(all(rows[side].index(c) == alphabets[side].index(c) for c in observed[side]))
            if move is not None:
                side, i, j = move
                self.assertEqual(sum(a != b for a, b in zip(rows[side], alphabets[side])), 2)
                self.assertEqual(rows[1-side], alphabets[1-side])

    def test_restores_a_discarded_feasible_plaintext(self):
        truth = ascii_uppercase * 4
        setting = (3, 7, 5, 7, 9)
        alphabets = (ascii_uppercase, ascii_uppercase[::-1])
        ciphertext = encode(truth, alphabets, setting)
        cribs = [(i, truth[i-1]) for i in range(1, 9)]
        observed = ({p for _, p in cribs}, {ciphertext[i-1] for i, _ in cribs})
        letters = list(alphabets[0])
        free = [i for i, c in enumerate(letters) if c not in observed[0]]
        letters[free[0]], letters[free[1]] = letters[free[1]], letters[free[0]]
        altered = (''.join(letters), alphabets[1])
        readings = set()
        for rows, _ in neighbors(altered, observed):
            text = decode(ciphertext, setting, rows)
            self.assertTrue(all(text[i-1] == p for i, p in cribs))
            self.assertEqual(encode(text, rows, setting), ciphertext)
            readings.add(text)
        self.assertNotEqual(decode(ciphertext, setting, altered), truth)
        self.assertIn(truth, readings)
