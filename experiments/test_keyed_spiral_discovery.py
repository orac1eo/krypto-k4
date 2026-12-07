import json
import unittest

from english_model import DATA, HELD_OUT
from keyed_spiral_discovery import WINDOWS, plant
from keyed_spiral_periodic import composed_route
from keyed_spiral_periods import rules, verdict
from material_clue import CONVENTIONS
from test_keyed_spiral_periodic import literal_encrypt


class DiscoveryControlTests(unittest.TestCase):
    def test_all_new_plants_match_independent_literal_encoder(self):
        samples = json.loads(WINDOWS.read_text())['samples']
        self.assertEqual([s['work'] for s in samples], list(HELD_OUT))
        for trial, sample in enumerate(samples):
            truth = sample['text']
            ciphertext, cribs, order, key, convention = plant(truth, trial)
            self.assertEqual(ciphertext, literal_encrypt(truth, order, key, [0], convention))
            self.assertEqual(len(cribs), 24)
            self.assertEqual([i for i, _ in cribs], list(range(22, 35))+list(range(64, 75)))
            route = composed_route(97, order)
            inverse = [route.index(i) for i in range(97)]
            plain, cipher, sign = CONVENTIONS[convention]
            values = [(cipher.index(ciphertext[inverse[i-1]])+sign*plain.index(ch)) % 26 for i, ch in cribs]
            self.assertEqual(verdict(values, rules(cribs, 26)), 3)
            self.assertTrue(all(value == key[(i-1) % 26] for (i, _), value in zip(cribs, values)))

    def test_windows_are_disjoint_from_both_previous_fixtures(self):
        prior = []
        for name in json.loads((DATA/'english-windows.json').read_text()):
            work, offset = name.split('@')
            prior.append((work, int(offset)))
        prior += [(s['work'], s['start']) for s in
                  json.loads((DATA/'english-validation-windows.json').read_text())['samples']]
        for sample in json.loads(WINDOWS.read_text())['samples']:
            self.assertEqual(len(sample['text']), 97)
            for work, start in prior:
                if work == sample['work']:
                    self.assertFalse(max(start, sample['start']) < min(start+97, sample['start']+97))
