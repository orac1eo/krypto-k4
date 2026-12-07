import unittest
from string import ascii_uppercase

from component_connectivity import alphabets_for, legal_placements, placement, ranked_components
from independent_wheels import components_for
from periods import DEFAULT_INPUT, read_cribs
from two_carry_controls import encode
from two_carry_wheels import decode, model


class PlacementAlphabetTests(unittest.TestCase):
    def test_every_placement_preserves_cribs_and_reencrypts(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        setting = (12, 13, 2, 7, 11)
        components, _ = model(components_for(ciphertext, cribs), *setting[:2])
        ranked = ranked_components(components, setting[2:])
        states = legal_placements(ranked)
        self.assertEqual(len(states), 410)
        for state in states:
            alphabets = alphabets_for(ranked, state)
            for alphabet in alphabets:
                self.assertEqual(sorted(alphabet), list(ascii_uppercase))
            self.assertEqual(placement(ranked, alphabets), state)
            reading = decode(ciphertext, setting, alphabets)
            self.assertTrue(all(reading[i - 1] == p for i, p in cribs))
            self.assertEqual(encode(reading, alphabets, setting), ciphertext)

    def test_invalid_offsets_and_collisions(self):
        ranked = [{(0, 'A'): 0, (1, 'B'): 1}, {(0, 'C'): 0, (1, 'D'): 1}]
        for state in ((), (26,), (-1,), (0,)):
            with self.assertRaises(ValueError):
                alphabets_for(ranked, state)
        alphabets = alphabets_for(ranked, (7,))
        self.assertEqual(alphabets[0][0], 'A')
        self.assertEqual(alphabets[0][7], 'C')
        self.assertEqual(alphabets[1][1], 'B')
        self.assertEqual(alphabets[1][8], 'D')
