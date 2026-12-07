"""Checks for frozen unknown-alphabet recovery controls."""

from hashlib import sha256
import json
from pathlib import Path
import unittest

from fourgram_model import score
from keyword_alphabet_discovery import DATA, PLAN, WINDOWS, make_plan, prior_intervals


class KeywordAlphabetDiscoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads(PLAN.read_text())
        cls.windows = json.loads(WINDOWS.read_text())
        cls.result = json.loads((DATA / 'keyword-alphabet-discovery.json').read_text())

    def test_frozen_plan_and_disjoint_passages(self):
        self.assertEqual(json.loads(json.dumps(make_plan())), self.plan)
        self.assertEqual(self.windows['plan_sha256'], sha256(PLAN.read_bytes()).hexdigest())
        self.assertEqual(self.result['windows_sha256'], sha256(WINDOWS.read_bytes()).hexdigest())
        self.assertEqual(len(self.windows['samples']), 6)
        prior = prior_intervals()
        for sample in self.windows['samples']:
            start, work = sample['start'], sample['work']
            self.assertEqual(start, (sample['normalized_length'] - 97) * sample['numerator'] // 32)
            self.assertEqual(len(sample['text']), 97)
            for other_work, other_start, length in prior:
                self.assertFalse(work == other_work and max(start, other_start) < min(start + 97, other_start + length))
            prior.append((work, start, 97))
        self.assertFalse(set(self.plan['authors']) & set(self.plan['training_authors']))
        alphabets = [row['alphabet'] for row in self.plan['labels']]
        self.assertEqual(len(set(alphabets)), 128)
        for size in (16, 64, 128):
            self.assertEqual({a[::-1] for a in alphabets[:size]}, set(alphabets[:size]))

    def test_literal_plants_and_parent_coverage(self):
        alphabets = [row['alphabet'] for row in self.plan['labels']]
        for sample, trial in zip(self.windows['samples'], self.result['controls']):
            public, planted = trial['public'], trial['planted']
            self.assertEqual(planted['truth'], sample['text'])
            a, b = alphabets[planted['plain_id']], alphabets[planted['cipher_id']]
            encoded = ''.join(b[(a.index(x) + planted['key'][i % 26]) % 26]
                              for i, x in enumerate(sample['text']))
            self.assertEqual(encoded, public['ciphertext'])
            self.assertEqual(public['cribs'], [[i, sample['text'][i - 1]] for i in self.plan['clue_positions']])
            self.assertLess(planted['plain_id'], 16)
            self.assertLess(planted['cipher_id'], 16)
            # At this clue layout, positions22 and74 are the only repeated phase.
            expected = set()
            for ai, a in enumerate(alphabets):
                for bi, b in enumerate(alphabets):
                    shifts = [(b.index(encoded[i - 1]) - a.index(sample['text'][i - 1])) % 26 for i in (22, 74)]
                    if shifts[0] == shifts[1]:
                        expected.add((ai, bi))
            found = [(r['plain_id'], r['cipher_id']) for r in trial['records']]
            self.assertEqual(len(found), len(set(found)))
            self.assertEqual(set(found), expected)
            self.assertIn((planted['plain_id'], planted['cipher_id']), expected)

    def test_every_saved_optimum_and_nested_evaluation(self):
        alphabets = [row['alphabet'] for row in self.plan['labels']]
        known = {i - 1 for i in self.plan['clue_positions']}
        for trial in self.result['controls']:
            truth, ciphertext = trial['planted']['truth'], trial['public']['ciphertext']
            for row in trial['records']:
                a, b = alphabets[row['plain_id']], alphabets[row['cipher_id']]
                encoded = ''.join(b[(a.index(x) + row['key'][i % 26]) % 26]
                                  for i, x in enumerate(row['reading']))
                self.assertEqual(encoded, ciphertext)
                self.assertTrue(all(row['reading'][i] == truth[i] for i in known))
                self.assertEqual(score(row['reading'], known), row['score'])
                self.assertEqual(row['assignment_index'], row['key'][8] * 676 + row['key'][9] * 26 + row['key'][10])
            for nested in trial['nested']:
                size = nested['catalogue_size']
                rows = [r for r in trial['records'] if r['plain_id'] < size and r['cipher_id'] < size]
                expected = min(rows, key=lambda r: (-r['score'], r['plain_id'], r['cipher_id'], r['assignment_index']))
                self.assertEqual(expected, nested['winner'])
                self.assertEqual(nested['exact_recovery'], expected['reading'] == truth)
                self.assertEqual(nested['hidden_letters_correct'], sum(expected['reading'][i] == truth[i] for i in range(97) if i not in known))
                self.assertEqual(nested['parent_optima_above_truth'], sum(r['score'] > trial['truth_score'] for r in rows))


if __name__ == '__main__':
    unittest.main()
