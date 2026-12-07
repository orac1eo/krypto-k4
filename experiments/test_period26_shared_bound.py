"""Checks for systematic pair indexing and the shared-variable relaxation."""

from itertools import product
from random import Random
from shutil import which
import unittest

from period24_keyword_completion import run_jobs
from period26_bound import source_data
from period26_shared_bound import bounds, locate, prunable, sample_ordinals
from periodic_keyword_alphabets import recover


class IndexTests(unittest.TestCase):
    def test_direct_group_lookup_matches_literal_expansion(self):
        groups = [([2, 4], [6, 8, 10]), ([1], [0, 3]), ([5, 7, 9], [11])]
        selected, ends = sample_ordinals(groups)
        literal = [(g, a, b) for g, (left, right) in enumerate(groups) for a, b in product(left, right)]
        self.assertEqual(selected, list(range(len(literal))))
        for ordinal, expected in enumerate(literal):
            self.assertEqual(locate(ordinal, groups, ends), expected)

    def test_late_incumbent_preserves_earlier_equal_score(self):
        self.assertFalse(prunable(10, 3, 10, 9))
        self.assertTrue(prunable(10, 9, 10, 9))
        self.assertTrue(prunable(10, 12, 10, 9))
        self.assertTrue(prunable(9, 3, 10, 9))
        self.assertFalse(prunable(11, 12, 10, 9))


@unittest.skipUnless(which('g++'), 'g++ unavailable')
class RelaxationTests(unittest.TestCase):
    def test_seeded_literal_cipher_bounds_include_exact_optima(self):
        _, layout, alphabets, _, _ = source_data()
        rng = Random(58013)
        jobs = []
        for _ in range(6):
            plain, cipher = [rng.choice(alphabets) for _ in range(2)]
            truth = ''.join(rng.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ') for _ in range(97))
            key = [rng.randrange(26) for _ in range(26)]
            output, phase = [], 0
            for letter in truth:
                output.append(cipher[(plain.index(letter)+key[phase]) % 26])
                phase = (phase+1) % 26
            ciphertext = ''.join(output)
            cribs = [(i, truth[i-1]) for i, _ in layout]
            jobs.append(dict(ciphertext=ciphertext, cribs=cribs, plain_alphabet=plain,
                             cipher_alphabet=cipher,
                             key_mask=recover(ciphertext, cribs, plain, cipher, 26)['key_mask']))
        exact, _ = run_jobs(jobs)
        relaxed = bounds(jobs)['rows']
        for optimum, upper in zip(exact, relaxed):
            self.assertLessEqual(optimum['score'], upper['shared_bound'])
            self.assertLessEqual(upper['shared_bound'], upper['old_bound'])
        flat = bounds(jobs[:1], weights=[7]*(26**4))['rows'][0]
        self.assertEqual(flat['shared_bound'], flat['old_bound'])
        self.assertEqual(flat['shared_bound'], 76*7)


if __name__ == '__main__':
    unittest.main()
