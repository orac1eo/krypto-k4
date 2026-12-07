import unittest
from shutil import which
from string import ascii_uppercase

from fourgram_model import score
from native_wheel_search import run_jobs
from two_carry_controls import encode
from two_carry_search import optimize


@unittest.skipUnless(which("g++"), "native search requires a C++17 compiler")
class NativeWheelTests(unittest.TestCase):
    def job(self, seed):
        truth = 'THEQUICKBROWNFOXJUMPSOVERTHELAZYDOG' * 3
        alphabets = (ascii_uppercase, ascii_uppercase[::-1])
        setting = (3, 7, 5, 7, 9)
        cribs = [(i, truth[i-1]) for i in list(range(22, 35)) + list(range(64, 75))]
        return truth, {'ciphertext': encode(truth, alphabets, setting), 'cribs': cribs,
                       'setting': setting, 'alphabets': alphabets, 'seed': seed}

    def test_warm_zero_budget_matches_python_score(self):
        truth, job = self.job(23013)
        actual = run_jobs([job], restarts=1, proposals=0, warm_start=True)[0]
        expected = optimize(job['ciphertext'], job['cribs'], job['setting'], job['alphabets'],
                            seed=job['seed'], restarts=1, proposals=0, order=4, warm_start=True)
        self.assertEqual(actual['reading'], truth)
        self.assertEqual(actual['score'], expected['score'])
        self.assertEqual(actual['alphabets'], expected['alphabets'])

    def test_seeded_batch_repeatability_and_roundtrip(self):
        jobs = [self.job(seed)[1] for seed in (1, 23013, 2**64-1)]
        first = run_jobs(jobs, restarts=2, proposals=75)
        second = run_jobs(jobs, restarts=2, proposals=75)
        self.assertEqual(first, second)
        for job, result in zip(jobs, first):
            known = {i-1 for i, _ in job['cribs']}
            self.assertEqual(result['score'], score(result['reading'], known))
            self.assertEqual(encode(result['reading'], result['alphabets'], job['setting']), job['ciphertext'])
            self.assertTrue(all(result['reading'][i-1] == p for i, p in job['cribs']))
