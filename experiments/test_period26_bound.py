"""Independent checks of the period-26 admissible-bound pilot."""

from itertools import product
from random import Random
from shutil import which
import unittest

from fourgram_model import fourgram_table
from period24_keyword_completion import run_jobs
from period26_bound import native, source_data
from periodic_keyword_alphabets import recover


@unittest.skipUnless(which('g++'), 'g++ unavailable')
class BoundTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ciphertext, cls.cribs, cls.alphabets, cls.groups, _ = source_data()

    def test_fixed_parents_against_separate_factor_engine_and_literal_bound(self):
        # Fixed ordinal choices precede any outcome-dependent selection.
        pairs = [(left[0], right[0]) for left, right in self.groups[:4]]
        jobs = []
        outputs = []
        weights = fourgram_table()
        known = {i-1 for i, _ in self.cribs}
        for left, right in pairs:
            plain, cipher = self.alphabets[left], self.alphabets[right]
            job = dict(ciphertext=self.ciphertext, cribs=self.cribs,
                       plain_alphabet=plain, cipher_alphabet=cipher,
                       key_mask=recover(self.ciphertext, self.cribs, plain, cipher, 26)['key_mask'])
            jobs.append(job)
            result = native(self.ciphertext, self.cribs, [plain, cipher], [([0], [1])], 1)
            outputs.append(result)
            fixed = recover(self.ciphertext, self.cribs, plain, cipher, 26)['reading']
            bound = 0
            for start in range(94):
                if all(i in known for i in range(start, start+4)):
                    continue
                choices = [range(26) if i % 26 in (8, 9, 10) else [ord(fixed[i])-65]
                           for i in range(start, start+4)]
                bound += max(weights[((a*26+b)*26+c)*26+d] for a, b, c, d in product(*choices))
            self.assertEqual(result['largest_bound'], bound)
        separate, _ = run_jobs(jobs)
        for result, reference in zip(outputs, separate):
            self.assertEqual(result['score'], reference['score'])
            self.assertEqual(result['assignment_index'], reference['assignment_index'])
            self.assertGreaterEqual(result['largest_bound'], reference['score'])

    def test_complete_score_ties_keep_first_pair_and_smallest_assignment(self):
        left, right = self.groups[0][0][0], self.groups[0][1][0]
        alphabets = [self.alphabets[left], self.alphabets[right], self.alphabets[right]]
        result = native(self.ciphertext, self.cribs, alphabets, [([0], [1, 2])], 2,
                        weights=[0]*(26**4))
        self.assertEqual((result['best_pair'], result['assignment_index']), (0, 0))
        self.assertEqual((result['completed'], result['pruned']), (1, 1))
        self.assertEqual(result['score'], 0)

    def test_planted_literal_cipher_against_separate_completion(self):
        # Arbitrary plaintext is sufficient: this tests exact optimization,
        # not whether the language model recovers a particular passage.
        rng = Random(57013)
        for trial in range(3):
            plain, cipher = [rng.choice(self.alphabets) for _ in range(2)]
            key = [rng.randrange(26) for _ in range(26)]
            truth = ''.join(rng.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ') for _ in range(97))
            output = []
            phase = 0
            for letter in truth:
                output.append(cipher[(plain.index(letter)+key[phase]) % 26])
                phase = (phase+1) % 26
            ciphertext = ''.join(output)
            cribs = [(i, truth[i-1]) for i, _ in self.cribs]
            job = dict(ciphertext=ciphertext, cribs=cribs, plain_alphabet=plain,
                       cipher_alphabet=cipher,
                       key_mask=recover(ciphertext, cribs, plain, cipher, 26)['key_mask'])
            result = native(ciphertext, cribs, [plain, cipher], [([0], [1])], 1)
            reference, _ = run_jobs([job])
            self.assertEqual((result['score'], result['assignment_index']),
                             (reference[0]['score'], reference[0]['assignment_index']))
            self.assertGreaterEqual(result['largest_bound'], result['score'])


if __name__ == '__main__':
    unittest.main()
