"""Literal checks of compact matching groups and drift-parity semantics."""

from random import Random
from shutil import which
from time import perf_counter
import unittest

from periods import DEFAULT_INPUT, read_cribs
from progressive_catalogue import recover
from progressive_long_catalogue import LongBatch


def fixture(period, drift):
    rng = Random(72013+26*period+drift)
    letters = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
    alphabets = []
    for _ in range(8):
        rng.shuffle(letters)
        alphabets.append(''.join(letters))
    truth = ''.join(rng.choice(letters) for _ in range(97))
    key = [rng.randrange(26) for _ in range(period)]
    ciphertext = ''.join(alphabets[5][(alphabets[2].index(letter)+key[i%period]+drift*(i//period))%26]
                         for i, letter in enumerate(truth))
    _, layout = read_cribs(DEFAULT_INPUT)
    cribs = [(position, truth[position-1]) for position, _ in layout]
    return ciphertext, cribs, alphabets


@unittest.skipUnless(which('g++'), 'g++ unavailable')
class LongCatalogueTests(unittest.TestCase):
    def test_compact_join_against_literal_cartesian_pairs(self):
        for period in range(19, 27):
            drift = period*7%26
            ciphertext, cribs, alphabets = fixture(period, drift)
            batch = LongBatch(ciphertext, cribs, alphabets)
            try:
                raw = batch.request(period, perf_counter()+30)
            finally:
                batch.close()
            for row in raw['drifts']:
                actual = {(a, b) for left, right in row['matches']
                          for a in raw['plain_groups'][left] for b in raw['cipher_groups'][right]}
                expected = set()
                for a, plain in enumerate(alphabets):
                    for b, cipher in enumerate(alphabets):
                        try:
                            recover(ciphertext, cribs, plain, cipher, period, row['drift'])
                        except ValueError:
                            continue
                        expected.add((a, b))
                self.assertEqual(actual, expected)
                if row['drift'] == drift:
                    self.assertIn((2, 5), actual)
            for drift in range(13):
                self.assertEqual(raw['drifts'][drift]['matches'], raw['drifts'][drift+13]['matches'])

    def test_drift_parity_preserves_cribs_but_not_complete_readings(self):
        ciphertext, cribs, alphabets = fixture(26, 4)
        plain, cipher = alphabets[2], alphabets[5]
        first = recover(ciphertext, cribs, plain, cipher, 26, 4)
        second = recover(ciphertext, cribs, plain, cipher, 26, 17)
        self.assertNotEqual(first['reading'], second['reading'])
        representatives = {}
        for position, letter in cribs:
            i = position-1
            representatives.setdefault(i%26, i//26)
            self.assertEqual(first['reading'][i], letter)
            self.assertEqual(second['reading'][i], letter)
        for phase, cycle in representatives.items():
            self.assertEqual(second['key_mask'][phase], (first['key_mask'][phase]-13*cycle)%26)

    def test_invalid_scope_and_unsorted_input(self):
        with self.assertRaises(ValueError):
            LongBatch('AB', [(2, 'A'), (1, 'A')], ['ABCDEFGHIJKLMNOPQRSTUVWXYZ'])
        batch = LongBatch(*fixture(19, 3))
        try:
            with self.assertRaises(ValueError):
                batch.request(18, perf_counter()+30)
        finally:
            batch.close()


if __name__ == '__main__':
    unittest.main()
