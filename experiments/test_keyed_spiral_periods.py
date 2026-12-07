import unittest
from itertools import islice, permutations
from random import Random
from string import ascii_uppercase

from keyed_spiral_periodic import composed_route
from keyed_spiral_periods import rules, verdict, recover
from material_clue import CONVENTIONS
from periods import DEFAULT_INPUT, read_cribs
from spiral_phase_graph import analyze
from test_keyed_spiral_periodic import literal_encrypt


class KeyedSpiralPeriodTests(unittest.TestCase):
    def test_equality_solver_matches_phase_graph(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        for order in islice(permutations(range(8)), 8):
            route = composed_route(97, order)
            inverse = [route.index(i) for i in range(97)]
            for period in range(1, 27):
                specification = rules(cribs, period)
                graph = analyze(ciphertext, cribs, route, (period, 1))
                self.assertEqual(specification['crib_rank'], graph['crib_rank'])
                self.assertEqual(specification['training_rank'], graph['training_rank'])
                for convention, (plain, cipher, sign) in enumerate(CONVENTIONS):
                    values = [(cipher.index(ciphertext[inverse[i-1]])+sign*plain.index(ch)) % 26 for i, ch in cribs]
                    status = verdict(values, specification)
                    outcome = graph['outcomes'][convention]
                    self.assertEqual(bool(status & 1), outcome['training_fits'])
                    self.assertEqual(bool(status & 2), outcome['joint_fits'])
                    if outcome['training_fits']:
                        self.assertEqual(bool(status & 4), bool(outcome['holdout_conflicts']))

    def test_independent_plants_and_complete_recovery(self):
        rng = Random(48013)
        truth = ''.join(rng.choice(ascii_uppercase) for _ in range(97))
        cribs = [(i, truth[i-1]) for i in list(range(22, 35))+list(range(64, 75))]
        order = (7, 2, 0, 6, 3, 5, 4, 1)
        route = composed_route(97, order)
        inverse = [route.index(i) for i in range(97)]
        for period in (8, 9, 10, 14, 18, 26):
            key = [rng.randrange(26) for _ in range(period)]
            for convention, (plain, cipher, sign) in enumerate(CONVENTIONS):
                ciphertext = literal_encrypt(truth, order, key, [0], convention)
                values = [(cipher.index(ciphertext[inverse[i-1]])+sign*plain.index(ch)) % 26 for i, ch in cribs]
                spec = rules(cribs, period)
                self.assertEqual(verdict(values, spec), 3)
                recovered = recover(ciphertext, cribs, route, period, convention, values)
                self.assertEqual(recovered['complete_count'], 26**spec['free_slots'])
                self.assertTrue(all(a == '?' or a == b for a, b in zip(recovered['forced_mask'], truth)))
                if spec['free_slots'] <= 2:
                    self.assertEqual(len(recovered['readings']), recovered['complete_count'])
                    self.assertIn(truth, recovered['readings'])
                else:
                    self.assertIsNone(recovered['readings'])

    def test_preflight_ranks_and_holdout_constraints(self):
        _, cribs = read_cribs(DEFAULT_INPUT)
        for p in range(1, 27):
            spec = rules(cribs, p)
            self.assertEqual(spec['training_rank'], min(p, 13))
            self.assertLess(spec['crib_rank'], 24)
            self.assertEqual(len(spec['joint_rules']), 24-spec['crib_rank'])
        self.assertEqual(rules(cribs, 26)['free_slots'], 3)
        self.assertEqual(len(rules(cribs, 26)['predictions']), 1)
