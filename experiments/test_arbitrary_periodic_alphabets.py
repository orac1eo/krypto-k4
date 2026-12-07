"""Checks independent of SAT for periodic-alphabet certificates and witnesses."""

import copy
import importlib.util
import json
from pathlib import Path
import random
import unittest

from arbitrary_periodic_alphabets import (
    ABC, collision_certificate, equations, find_witness,
    verify_certificate, verify_witness,
)
from periods import DEFAULT_INPUT, read_cribs


class ArbitraryPeriodicAlphabetTests(unittest.TestCase):
    def test_saved_complete_classification(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        data = json.loads((Path(__file__).parents[1] / 'data/arbitrary-periodic-alphabets.json').read_text())
        self.assertEqual([r['period'] for r in data['records']], list(range(1, 27)))
        self.assertEqual(data['feasible_periods'], [8, 13, 16, 19, 20, 23, 24, 26])
        for row in data['records']:
            if row['certificate']:
                self.assertTrue(verify_certificate(ciphertext, cribs, row['period'], row['certificate']))
            else:
                self.assertTrue(verify_witness(ciphertext, cribs, row['period'], row['witness']))
        self.assertTrue(verify_witness(ciphertext, cribs, 19, data['distinct_period19_witness']))
        damaged = copy.deepcopy(data['distinct_period19_witness'])
        damaged['key'][0] = damaged['key'][1]
        with self.assertRaises(ValueError):
            verify_witness(ciphertext, cribs, 19, damaged)

    def test_four_observation_integer_identities(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        for period, letters, positions in ((11, 'EO', [22, 28, 66, 72]),
                                          (22, 'EO', [22, 28, 66, 72]),
                                          (12, 'BH', [28, 30, 64, 66]),
                                          (18, 'BH', [28, 30, 64, 66])):
            certificate = collision_certificate(ciphertext, cribs, period)
            self.assertEqual(certificate['letters'], letters)
            weights = certificate['observation_weights']
            self.assertEqual([i for (i, _), w in zip(cribs, weights) if w], positions)
            rows = equations(ciphertext, cribs, period)
            total = [sum(w * row[j] for w, row in zip(weights, rows)) for j in range(52 + period)]
            target = [0] * (52 + period)
            target[ABC.index(letters[0])], target[ABC.index(letters[1])] = 1, -1
            self.assertEqual(total, target)  # Exact integer identity, not only CRT residues.
            damaged = copy.deepcopy(certificate)
            damaged['observation_weights'][0] += 1
            with self.assertRaises(ValueError):
                verify_certificate(ciphertext, cribs, period, damaged)

    def test_planted_full_observations(self):
        for period in (3, 8, 11, 12, 18, 19, 22, 26):
            rng = random.Random(60000 + period)
            plain, cipher = [''.join(rng.sample(ABC, 26)) for _ in range(2)]
            key = rng.sample(range(26), period)
            reading = ''.join(rng.choice(ABC) for _ in range(97))
            ciphertext = ''.join(cipher[(plain.index(c) + key[i % period]) % 26]
                                 for i, c in enumerate(reading))
            cribs = list(enumerate(reading, 1))
            self.assertIsNone(collision_certificate(ciphertext, cribs, period))
            witness = dict(plain_alphabet=plain, cipher_alphabet=cipher, key=key,
                           reading=reading, distinct_key=True)
            self.assertTrue(verify_witness(ciphertext, cribs, period, witness))
        self.assertIsNotNone(collision_certificate('AA', [(1, 'A'), (2, 'B')], 1))

    @unittest.skipUnless(importlib.util.find_spec('pysat'), 'optional python-sat solver')
    def test_construct_new_witness(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        witness = find_witness(ciphertext, cribs, 19, True)
        self.assertTrue(verify_witness(ciphertext, cribs, 19, witness))


if __name__ == '__main__':
    unittest.main()
