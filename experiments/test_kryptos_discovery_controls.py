import hashlib
import json
import unittest

from k3 import encrypt as encrypt_k3
from kryptos_discovery_controls import FIXTURE, plant
from morse_author_controls import PASSAGE_SHA256
from periods import ALPHABETS
from test_keyed_spiral_periodic import literal_encrypt


class KryptosDiscoveryTests(unittest.TestCase):
    def test_source_versions_and_nonoverlapping_windows(self):
        fixture = json.loads(FIXTURE.read_text())
        k2, k3 = fixture['sources']
        self.assertEqual([len(source['plaintext']) for source in fixture['sources']], [370, 336])
        copper = k2['engraved_ciphertext_letters']
        self.assertEqual(k2['corrected_ciphertext_letters'], copper[:-8]+'S'+copper[-8:])
        alphabet, key = ALPHABETS['KRYPTOS'], 'ABSCISSA'
        decoded = ''.join(alphabet[(alphabet.index(ch)-alphabet.index(key[i % 8])) % 26]
                          for i, ch in enumerate(k2['corrected_ciphertext_letters']))
        self.assertEqual(decoded, k2['plaintext'])
        self.assertEqual(hashlib.sha256(decoded.encode('ascii')).hexdigest(), PASSAGE_SHA256['k2'])
        self.assertIn('UNDERGRUUND', decoded)
        self.assertTrue(decoded.endswith('XLAYERTWO'))
        self.assertEqual(encrypt_k3(k3['plaintext']), k3['ciphertext'])
        self.assertIn('DESPARATLY', k3['plaintext'])
        self.assertEqual(k3['plaintext'][317], 'X')
        self.assertTrue(k3['plaintext'].endswith('Q'))
        self.assertEqual([(s['source'], s['start']) for s in fixture['samples']],
                         [(name, start) for name in ('K2', 'K3') for start in (0, 97, 194)])
        sources = {source['name']: source['plaintext'] for source in fixture['sources']}
        for sample in fixture['samples']:
            self.assertEqual(sample['text'], sources[sample['source']][sample['start']:sample['start']+97])
            self.assertEqual(len(sample['text']), 97)

    def test_all_plants_match_independent_literal_encoder(self):
        samples = json.loads(FIXTURE.read_text())['samples']
        for trial, sample in enumerate(samples):
            truth = sample['text']
            ciphertext, cribs, order, key, convention = plant(truth, trial)
            self.assertEqual(ciphertext, literal_encrypt(truth, order, key, [0], convention))
            self.assertEqual(cribs, [(i, truth[i-1]) for i in list(range(22, 35))+list(range(64, 75))])
