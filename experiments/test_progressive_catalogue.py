"""Literal Cartesian comparisons and unknown-alphabet planted controls."""
from random import Random
from shutil import which
import unittest
from period26_bound import source_data
from progressive_catalogue import census, recover

@unittest.skipUnless(which('g++'), 'g++ unavailable')
class ProgressiveTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        _, cls.layout, cls.alphabets, _, _ = source_data()

    def planted(self, p, d, alphabet_count=None):
        rng = Random(67013 + 26 * p + d)
        alphabets = self.alphabets if alphabet_count is None else rng.sample(self.alphabets, alphabet_count)
        a, b = (rng.randrange(len(alphabets)), rng.randrange(len(alphabets)))
        plain, cipher = (alphabets[a], alphabets[b])
        truth = ''.join((rng.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ') for _ in range(97)))
        key = [rng.randrange(26) for _ in range(p)]
        output = []
        phase = cycle = 0
        for letter in truth:
            output.append(cipher[(plain.index(letter) + key[phase] + d * cycle) % 26])
            phase += 1
            if phase == p:
                phase = 0
                cycle += 1
        ciphertext = ''.join(output)
        cribs = [(i, truth[i - 1]) for i, _ in self.layout]
        result = census(ciphertext, cribs, alphabets, p)
        self.assertTrue(any((a in left and b in right for left, right in result['drifts'][d]['groups'])))
        recover(ciphertext, cribs, plain, cipher, p, d)
        return (ciphertext, cribs, alphabets, result)

    def test_unknown_alphabets_in_full_catalogue(self):
        for p in (5, 7, 18):
            for d in (0, 1, 13, 25):
                with self.subTest(period=p, drift=d):
                    self.planted(p, d)

    def test_tiny_catalogue_literal_all_pairs_and_drifts(self):
        for p, d in ((1, 1), (2, 13), (5, 25), (7, 1), (18, 13)):
            ciphertext, cribs, alphabets, result = self.planted(p, d, 8)
            for row in result['drifts']:
                expected = set()
                for a, plain in enumerate(alphabets):
                    for b, cipher in enumerate(alphabets):
                        try:
                            recover(ciphertext, cribs, plain, cipher, p, row['drift'])
                        except ValueError:
                            continue
                        expected.add((a, b))
                actual = {(a, b) for left, right in row['groups'] for a in left for b in right}
                self.assertEqual(actual, expected)

    def test_unsorted_crib_positions_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'strictly increasing'):
            census('AB', [(2, 'A'), (1, 'A')], ['ABCDEFGHIJKLMNOPQRSTUVWXYZ'], 1)

    def test_same_phase_conflict_is_valid_with_progression(self):
        alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        ciphertext = 'AB'
        cribs = [(1, 'A'), (2, 'A')]
        result = census(ciphertext, cribs, [alphabet], 1)
        self.assertEqual(result['drifts'][1]['groups'], [[[0], [0]]])
        self.assertEqual(result['drifts'][0]['groups'], [])
if __name__ == '__main__':
    unittest.main()
