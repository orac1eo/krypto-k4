import json
from itertools import product
from random import Random
import shutil
import unittest

from fourgram_model import score
from keyed_spiral_completions import prepare, run_jobs
from keyed_spiral_periodic import composed_route
from periods import DEFAULT_INPUT
from test_keyed_spiral_periodic import literal_encrypt


@unittest.skipUnless(shutil.which('g++'), 'C++17 compiler unavailable')
class CompletionTests(unittest.TestCase):
    def test_native_top100_matches_independent_python_brute_force(self):
        truth = next(iter(json.loads(DEFAULT_INPUT.with_name('english-windows.json').read_text()).values()))
        rng = Random(490130)
        order = rng.sample(range(8), 8)
        key = [rng.randrange(26) for _ in range(26)]
        convention = 5
        ciphertext = literal_encrypt(truth, order, key, [0], convention)
        cribs = [(i, truth[i-1]) for i in list(range(22, 35))+list(range(64, 75))]
        observed = {(i-1) % 26 for i, _ in cribs}
        job = {'ciphertext': ciphertext, 'cribs': cribs, 'route': composed_route(97, order),
               'convention': convention,
               'key_mask': ''.join(chr(65+k) if i in observed else '?' for i, k in enumerate(key))}
        result = run_jobs([job])
        _, _, base, changes = prepare(job)
        known = {i-1 for i, _ in cribs}
        brute = []
        for index, values in enumerate(product(range(26), repeat=3)):
            letters = base.copy()
            for position, variable, table in changes:
                letters[position] = table[values[variable]]
            reading = ''.join(chr(65+x) for x in letters)
            brute.append((score(reading, known), -index, reading))
        brute.sort(reverse=True)
        self.assertEqual([(r['score'], -r['assignment_index'], r['reading']) for r in result['top100']], brute[:100])
        best = result['best_per_parent'][0]
        self.assertEqual((best['score'], -best['assignment_index'], best['reading']), brute[0])
        self.assertIn(truth, [r[2] for r in brute])

    def test_invalid_free_dimension_is_rejected(self):
        job = {'ciphertext': 'A'*97, 'cribs': [], 'route': list(range(97)),
               'convention': 0, 'key_mask': 'A'*26}
        with self.assertRaises(ValueError):
            prepare(job)
