"""Independent checks for progressive-key certificates and rank symmetries."""

import copy
import importlib.util
import json
from math import gcd
from pathlib import Path
import random
import unittest

from arbitrary_periodic_alphabets import ABC
from periods import DEFAULT_INPUT, read_cribs
from progressive_periodic_alphabets import (
    UNITS, exclusion, find_witness, orbit, scale_witness, verify_certificate, verify_witness,
)


class ProgressivePeriodicAlphabetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((Path(__file__).parents[1] / 'data/progressive-periodic-alphabets.json').read_text())

    def test_all_labelled_certificates_and_witnesses(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        rows = self.data['records']
        self.assertEqual([(r['period'], r['drift']) for r in rows], [(p, d) for p in range(1, 27) for d in range(26)])
        self.assertEqual(self.data['counts'], {'feasible': 402, 'excluded': 274, 'unresolved': 0})
        for row in rows:
            if row['certificate']:
                self.assertTrue(verify_certificate(ciphertext, cribs, row['period'], row['drift'], row['certificate']))
            else:
                self.assertTrue(verify_witness(ciphertext, cribs, row['period'], row['drift'], row['witness']))
        self.assertTrue(all(r['status'] == 'excluded' for r in rows if r['period'] < 5))
        self.assertTrue(any(r['status'] == 'feasible' for r in rows if r['period'] == 5))
        ordinary = json.loads((Path(__file__).parents[1] / 'data/arbitrary-periodic-alphabets.json').read_text())
        self.assertEqual([r['period'] for r in rows if r['drift'] == 0 and r['status'] == 'feasible'], ordinary['feasible_periods'])

    def test_unit_orbits_and_literal_scaling(self):
        for drift in range(26):
            representative, multiplier = orbit(drift)
            self.assertEqual(gcd(drift, 26), gcd(representative, 26))
            self.assertEqual(representative * multiplier % 26, drift)
            self.assertEqual({representative * u % 26 for u in UNITS},
                             {d for d in range(26) if gcd(d, 26) == gcd(drift, 26)})
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        canonical = {(r['period'], r['drift']): r for r in self.data['canonical']}
        for row in self.data['records']:
            if row['witness']:
                source = canonical[row['period'], row['representative']]['witness']
                rebuilt = scale_witness(source, row['unit_multiplier'])
                self.assertEqual(rebuilt, row['witness'])
                self.assertEqual(rebuilt['reading'], source['reading'])
                self.assertTrue(verify_witness(ciphertext, cribs, row['period'], row['drift'], rebuilt))
        with self.assertRaises(ValueError):
            scale_witness(next(r['witness'] for r in self.data['canonical'] if r['witness']), 2)

    def test_planted_progressive_controls_and_period_bound(self):
        for period, drift in ((1, 1), (4, 13), (5, 1), (5, 2), (5, 13), (19, 13), (26, 2)):
            rng = random.Random(64000 + period * 26 + drift)
            plain, cipher = [''.join(rng.sample(ABC, 26)) for _ in range(2)]
            key = [rng.randrange(26) for _ in range(period)]
            reading = ''.join(rng.choice(ABC) for _ in range(97))
            ciphertext = ''.join(cipher[(plain.index(x) + key[i % period] + drift * (i // period)) % 26]
                                 for i, x in enumerate(reading))
            cribs = list(enumerate(reading, 1))
            witness = dict(plain_alphabet=plain, cipher_alphabet=cipher, key=key, reading=reading)
            self.assertTrue(verify_witness(ciphertext, cribs, period, drift, witness))
            self.assertIsNone(exclusion(ciphertext, cribs, period, drift))
            guaranteed = period * 26 // gcd(drift, 26)
            shift = lambda i: (key[i % period] + drift * (i // period)) % 26
            self.assertTrue(all(shift(i) == shift(i + guaranteed) for i in range(2 * guaranteed)))
            damaged = copy.deepcopy(witness)
            damaged['key'][0] = (damaged['key'][0] + 1) % 26
            with self.assertRaises(ValueError):
                verify_witness(ciphertext, cribs, period, drift, damaged)

    def test_certificate_tampering(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        for kind in ('rank_collision', 'inconsistent_equations'):
            row = next(r for r in self.data['records'] if r['certificate'] and r['certificate']['kind'] == kind)
            certificate = copy.deepcopy(row['certificate'])
            certificate['observation_weights'][0] += 1
            with self.assertRaises(ValueError):
                verify_certificate(ciphertext, cribs, row['period'], row['drift'], certificate)

    @unittest.skipUnless(importlib.util.find_spec('pysat'), 'optional python-sat solver')
    def test_construct_minimum_primer_witness(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        for drift in (1, 2):
            witness, unresolved = find_witness(ciphertext, cribs, 5, drift)
            self.assertIsNone(unresolved)
            self.assertTrue(verify_witness(ciphertext, cribs, 5, drift, witness))


if __name__ == '__main__':
    unittest.main()
