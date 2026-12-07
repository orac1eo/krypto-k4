"""Persistent input must preserve every single-period signature join."""

from random import Random
from shutil import which
from time import perf_counter
import unittest

from progressive_catalogue import census
from progressive_catalogue_batch import Batch


@unittest.skipUnless(which('g++'), 'g++ unavailable')
class BatchTests(unittest.TestCase):
    def fixture(self):
        rng = Random(68013)
        letters = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
        alphabets = []
        for _ in range(8):
            rng.shuffle(letters)
            alphabets.append(''.join(letters))
        truth = ''.join(rng.choice(letters) for _ in range(97))
        key = [rng.randrange(26) for _ in range(5)]
        ciphertext = ''.join(alphabets[3][(alphabets[2].index(c)+key[i%5]+13*(i//5))%26]
                             for i, c in enumerate(truth))
        positions = list(range(22, 35))+list(range(64, 75))
        return ciphertext, [(i, truth[i-1]) for i in positions], alphabets

    def test_all_periods_match_single_period_engine(self):
        ciphertext, cribs, alphabets = self.fixture()
        batch = Batch(ciphertext, cribs, alphabets)
        try:
            for p in (5, 6, 1, 2, 3, 4, *range(7, 19)):
                expected = census(ciphertext, cribs, alphabets, p)
                actual = batch.request(p, perf_counter()+30)
                for key in ('period', 'free_slots', 'drifts'):
                    self.assertEqual(actual[key], expected[key])
        finally:
            batch.close()

    def test_expired_deadline_terminates_child(self):
        batch = Batch(*self.fixture())
        try:
            with self.assertRaises(TimeoutError):
                batch.request(5, perf_counter()-1)
            self.assertIsNotNone(batch.process.poll())
        finally:
            batch.close()

    def test_unsorted_input_rejected(self):
        with self.assertRaises(ValueError):
            Batch('AB', [(2, 'A'), (1, 'A')], ['ABCDEFGHIJKLMNOPQRSTUVWXYZ'])


if __name__ == '__main__':
    unittest.main()
