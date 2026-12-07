"""Literal checks for common-alphabet Beaufort classification and completion."""

import copy
import importlib.util
import json
from pathlib import Path
import random
import unittest

from arbitrary_periodic_alphabets import ABC
from common_beaufort import collision, find_witness, mask_for, verify_certificate, verify_witness
from fourgram_model import score
from periods import DEFAULT_INPUT, read_cribs


class CommonBeaufortTests(unittest.TestCase):
    def test_saved_certificates_and_witnesses(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        data = json.loads((Path(__file__).parents[1] / 'data/common-beaufort.json').read_text())
        self.assertEqual([r['period'] for r in data['classification']], list(range(1, 27)))
        self.assertEqual(data['feasible_lengths'], [23, 26])
        for row in data['classification']:
            if row['certificate']:
                self.assertTrue(verify_certificate(ciphertext, cribs, row['period'], row['certificate']))
            else:
                self.assertTrue(verify_witness(ciphertext, cribs, row['period'], row['witness']))
        self.assertEqual(data['catalogue_counts'], {'23': 0, '26': 1270})
        self.assertEqual(len(data['records']), 1270)
        self.assertEqual(data['implicit_completions'], 1270 * 26 ** 3)
        for row in data['records']:
            self.assertTrue(verify_witness(ciphertext, cribs, 26, row))
            self.assertEqual(score(row['reading'], {i - 1 for i, _ in cribs}), row['score'])
            self.assertEqual(row['key'], [25 - k for k in row['additive_key']])

    def test_planted_controls_and_damaged_witness(self):
        for period in (8, 13, 16, 19, 20, 23, 24, 26):
            rng = random.Random(62000 + period)
            alphabet = ''.join(rng.sample(ABC, 26))
            key = [rng.randrange(26) for _ in range(period)]
            reading = ''.join(rng.choice(ABC) for _ in range(97))
            ciphertext = ''.join(alphabet[(key[i % period] - alphabet.index(x)) % 26]
                                 for i, x in enumerate(reading))
            cribs = list(enumerate(reading, 1))
            self.assertIsNone(collision(ciphertext, cribs, period))
            self.assertEqual(mask_for(ciphertext, cribs, alphabet, period), key)
            witness = dict(alphabet=alphabet, key=key, reading=reading)
            self.assertTrue(verify_witness(ciphertext, cribs, period, witness))
            damaged = copy.deepcopy(witness)
            damaged['key'][0] = (damaged['key'][0] + 1) % 26
            with self.assertRaises(ValueError):
                verify_witness(ciphertext, cribs, period, damaged)

    def test_reciprocity_certificate(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        for period in (8, 16, 24):
            certificate = collision(ciphertext, cribs, period)
            self.assertEqual(certificate['letters'], 'AZ')
            self.assertEqual([(i, w) for (i, _), w in zip(cribs, certificate['observation_weights']) if w],
                             [(23, 1), (71, -1)])
            damaged = copy.deepcopy(certificate)
            damaged['observation_weights'][0] += 1
            with self.assertRaises(ValueError):
                verify_certificate(ciphertext, cribs, period, damaged)

    @unittest.skipUnless(importlib.util.find_spec('pysat'), 'optional python-sat solver')
    def test_new_standard_beaufort_witnesses(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        for period in (23, 26):
            witness = find_witness(ciphertext, cribs, period)
            self.assertTrue(verify_witness(ciphertext, cribs, period, witness))


if __name__ == '__main__':
    unittest.main()
