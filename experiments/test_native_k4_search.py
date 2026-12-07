import unittest
from itertools import islice

from native_k4_search import SEED_BASE, retain, selected_jobs
from periods import DEFAULT_INPUT, read_cribs
from two_carry_wheels import decode


class NativeK4SearchTests(unittest.TestCase):
    def test_retention_is_distinct_and_keeps_earlier_ties(self):
        best = {}
        for reading, value in [('A', 3), ('B', 2), ('A', 3), ('C', 2), ('D', 4)]:
            retain(best, {'reading': reading, 'score': value}, 'score', limit=2)
        self.assertEqual(set(best), {'A', 'D'})
        retain(best, {'reading': 'E', 'score': 3}, 'score', limit=2)
        self.assertEqual(set(best), {'A', 'D'})

    def test_sorted_placement_jobs_have_stable_seeds_and_valid_clues(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        setting = (12, 13, 2, 7, 11)
        jobs = list(islice(selected_jobs(ciphertext, cribs, [setting]), 2))
        self.assertLess(jobs[0][1]['placement'], jobs[1][1]['placement'])
        for index, (job, label) in enumerate(jobs):
            self.assertEqual(job['seed'], SEED_BASE + index)
            self.assertEqual(label['ordinal'], index)
            self.assertEqual(label['placement_index'], index)
            reading = decode(ciphertext, setting, job['alphabets'])
            self.assertTrue(all(reading[i-1] == p for i, p in cribs))
