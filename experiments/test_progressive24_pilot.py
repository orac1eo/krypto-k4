"""Independent progressive correction and fixed pilot-scope checks."""

from itertools import product
import json
from random import Random
from shutil import which
import unittest

from english_model import DATA
from fourgram_model import score
from period24_keyword_completion import run_jobs
from periods import DEFAULT_INPUT, read_cribs
from progressive24_pilot import corrected_job, sample_ranges
from progressive23_completion import verify_original


class Progressive24PilotTests(unittest.TestCase):
    def test_frozen_disjoint_ranges_and_saved_results(self):
        artifact = json.loads((DATA/'progressive24-pilot.json').read_text())
        expected = sample_ranges(15224)
        self.assertEqual(artifact['ranges'], [list(pair) for pair in expected])
        selected = [i for start, end in expected for i in range(start, end)]
        self.assertEqual(len(set(selected)), 192)
        self.assertEqual([row['ordinal'] for row in artifact['records']], selected)
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        for row in artifact['records']:
            verify_original(row, ciphertext, cribs, row['plain_alphabet'], row['cipher_alphabet'], row['drift'])
            self.assertEqual(score(row['reading'], {i-1 for i, _ in cribs}), row['score'])
            self.assertEqual(row['transitions'], 932230)
            self.assertLess(row['assignment_index'], 26**5)

    @unittest.skipUnless(which('g++'), 'g++ unavailable')
    def test_two_free_values_against_original_progressive_bruteforce(self):
        rng = Random(74013)
        letters = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
        rng.shuffle(letters)
        plain = ''.join(letters)
        rng.shuffle(letters)
        cipher = ''.join(letters)
        truth = next(iter(json.loads((DATA/'english-windows.json').read_text()).values()))
        key = [rng.randrange(26) for _ in range(24)]
        drift = 13
        ciphertext = ''.join(cipher[(plain.index(c)+key[i%24]+drift*(i//24))%26]
                             for i, c in enumerate(truth))
        _, layout = read_cribs(DEFAULT_INPUT)
        cribs = [(i, truth[i-1]) for i, _ in layout]
        job = corrected_job(ciphertext, cribs, plain, cipher, drift)
        for phase in (10, 11, 12):
            job['key_mask'][phase] = key[phase]
        candidates = []
        for a, b in product(range(26), repeat=2):
            candidate = key.copy()
            candidate[13], candidate[14] = a, b
            reading = ''.join(plain[(cipher.index(c)-candidate[i%24]-drift*(i//24))%26]
                              for i, c in enumerate(ciphertext))
            candidates.append((score(reading, {i-1 for i, _ in cribs}), a*26+b, reading))
        expected = min(candidates, key=lambda row: (-row[0], row[1]))
        result, _ = run_jobs([job])
        self.assertEqual((result[0]['score'], result[0]['assignment_index'], result[0]['reading']), expected)
        verify_original(result[0], ciphertext, cribs, plain, cipher, drift)


if __name__ == '__main__':
    unittest.main()
