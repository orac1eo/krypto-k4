import unittest
from string import ascii_uppercase

from two_carry_component_search import optimize, translate
from two_carry_controls import encode


class ComponentSearchTests(unittest.TestCase):
    def test_translation_paths_collisions_and_inverse(self):
        alphabets = ascii_uppercase, ascii_uppercase[::-1]
        component = {(0, c) for c in 'ABDF'} | {(1, c) for c in 'XYZ'}
        observed = (set('ABDFM'), set('XYZC'))
        for offset in range(26):
            collision = any(alphabets[side][(alphabets[side].index(letter) + offset) % 26]
                            in observed[side] - {c for s, c in component if s == side}
                            for side, letter in component)
            moved = translate(alphabets, component, observed, offset)
            if collision:
                self.assertIsNone(moved)
                continue
            self.assertIsNotNone(moved)
            for side in (0, 1):
                self.assertEqual(set(moved[side]), set(ascii_uppercase))
                for letter in observed[side]:
                    expected = (alphabets[side].index(letter) + (offset if (side, letter) in component else 0)) % 26
                    self.assertEqual(moved[side].index(letter), expected)
            self.assertEqual(translate(moved, component, observed, -offset), alphabets)

    def test_optimizer_preserves_plaintext_constraints(self):
        truth = 'THEQUICKBROWNFOXJUMPSOVERTHELAZYDOG' * 3
        alphabets = ascii_uppercase, ascii_uppercase[::-1]
        setting = 3, 7, 5, 7, 9
        ciphertext = encode(truth, alphabets, setting)
        cribs = [(i, truth[i-1]) for i in list(range(22, 35)) + list(range(64, 75))]
        result = optimize(ciphertext, cribs, setting, alphabets, seed=17, restarts=1, proposals=100)
        self.assertEqual(encode(result['reading'], result['alphabets'], setting), ciphertext)
        self.assertTrue(all(result['reading'][i-1] == p for i, p in cribs))
