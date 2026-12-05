import unittest
from random import Random
from string import ascii_uppercase

from independent_wheels import components_for, rank_components, scan, symbolic


class IndependentWheelsTests(unittest.TestCase):
    def test_two_distinct_alphabets_with_nonzero_initial_shift(self):
        rng = Random(14013)
        plain_alphabet = ''.join(rng.sample(ascii_uppercase, 26))
        cipher_alphabet = ''.join(rng.sample(ascii_uppercase, 26))
        plaintext = ascii_uppercase * 4
        q, offset, a, b, c = 3, 2, 5, 7, 11
        fast, slow = c, 0
        ciphertext = []
        for i, p in enumerate(plaintext):
            if i and (i + offset) % q == 0:
                slow += b
            ciphertext.append(cipher_alphabet[(plain_alphabet.index(p) + fast + slow) % 26])
            fast += a
        ciphertext = ''.join(ciphertext)
        cribs = list(enumerate(plaintext, 1))
        components, cycles = symbolic(components_for(ciphertext, cribs), q, offset)
        self.assertTrue(all((x * a + y * b) % 26 == 0 for x, y in cycles))
        ranks = rank_components(components, a, b)
        self.assertIsNotNone(ranks)
        for component in ranks:
            differences = set()
            for (side, letter), rank in component.items():
                original = plain_alphabet.index(letter) if side == 0 else (cipher_alphabet.index(letter) - c) % 26
                differences.add((original - rank) % 26)
            self.assertEqual(len(differences), 1)
        _, survivors = scan(ciphertext, cribs, maximum_period=3)
        self.assertIn((q, offset, a, b), survivors)

    def test_collisions_apply_separately_to_each_alphabet(self):
        cross_domain = [{(0, 'A'): (0, 0), (1, 'B'): (0, 0)}]
        same_domain = [{(0, 'A'): (0, 0), (0, 'B'): (0, 0)}]
        self.assertIsNotNone(rank_components(cross_domain, 1, 1))
        self.assertIsNone(rank_components(same_domain, 1, 1))
