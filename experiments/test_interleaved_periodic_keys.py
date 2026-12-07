import unittest
from itertools import cycle
from random import Random
from string import ascii_uppercase

from interleaved_periodic_keys import analyze, design, routes
from material_clue import CONVENTIONS
from periods import DEFAULT_INPUT, read_cribs
from test_spiral_periodic_keys import walker
from test_worksheet_phased_wheels import literal_turn


class InterleavedPeriodicTests(unittest.TestCase):
    def test_independent_literal_composition_recovers_plants(self):
        rng = Random(42013)
        truth = (ascii_uppercase*4)[:97]
        cribs = [(i, truth[i-1]) for i in list(range(22, 35))+list(range(64, 75))]
        for name, route in routes(97).items():
            for periods in ((4, 7), (6, 6)):
                first, second = ([rng.randrange(26) for _ in range(p)] for p in periods)
                for convention, (plain, cipher, sign) in enumerate(CONVENTIONS):
                    wheel = cycle(first)
                    values = [(-sign*plain.index(p)+next(wheel)) % 26 for p in truth]
                    if name == 'spiral-12':
                        order = walker(97, 12, 1, True)
                        values = [values[i] for i in order]
                    else:
                        widths = [int(n) for n in name.split('-')]
                        values = literal_turn(literal_turn(values, widths[0]), widths[1])
                    wheel = cycle(second)
                    ciphertext = ''.join(cipher[(value+next(wheel)) % 26] for value in values)
                    outcome = analyze(ciphertext, list(reversed(cribs)), route, periods)['outcomes'][convention]
                    self.assertTrue(outcome['training_fits'])
                    self.assertTrue(outcome['joint_fits'])
                    self.assertFalse(outcome['holdout_conflicts'])
                    self.assertTrue(all(a == '?' or a == b for a, b in zip(outcome['forced_mask'], truth)))
                    self.assertLessEqual(outcome['distinct_full_shifts'], 26**(sum(periods)-1))
                    if outcome['distinct_full_shifts'] == 1:
                        self.assertEqual(outcome['particular_reading'], truth)

    def test_real_rejection_certificates_are_literal_linear_contradictions(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        rejected = 0
        for route in routes(97).values():
            result = analyze(ciphertext, cribs, route, (4, 7))
            full = design(route, (4, 7))
            outputs = [j-1 for j in result['crib_output_positions']]
            rows = [full[j] for j in outputs]
            for outcome in result['outcomes']:
                if outcome['joint_fits']:
                    continue
                rejected += 1
                plain, cipher, sign = CONVENTIONS[outcome['convention']]
                values = [(cipher.index(ciphertext[j])+sign*plain.index(p)) % 26 for j, (_, p) in zip(outputs, cribs)]
                certificate = outcome['contradiction']
                selected = [j for j, (i, _) in enumerate(cribs) if i in certificate['plaintext_positions']]
                selected_rows, selected_values = [rows[j] for j in selected], [values[j] for j in selected]
                weights, prime = certificate['weights'], certificate['prime']
                self.assertTrue(all(sum(w*row[k] for w, row in zip(weights, selected_rows)) % prime == 0 for k in range(11)))
                self.assertEqual(sum(w*v for w, v in zip(weights, selected_values)) % prime, certificate['nonzero_residue'])
                self.assertNotEqual(certificate['nonzero_residue'], 0)
        self.assertGreater(rejected, 0)
