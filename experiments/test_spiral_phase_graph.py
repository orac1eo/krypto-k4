import unittest
from itertools import cycle, product
from random import Random
from string import ascii_uppercase

from interleaved_periodic_keys import analyze as field_analyze, routes as earlier_routes
from material_clue import CONVENTIONS
from periods import DEFAULT_INPUT, read_cribs
from spiral_phase_graph import PERIODS, PhaseGraph, analyze
from test_spiral_periodic_keys import walker


class SpiralPhaseGraphTests(unittest.TestCase):
    def test_all_stage42_settings_match_two_field_solver(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        for route in earlier_routes(97).values():
            for periods in product(PERIODS, repeat=2):
                graph = analyze(ciphertext, cribs, route, periods)
                fields = field_analyze(ciphertext, cribs, route, periods)
                self.assertEqual(fields['full_ranks'], [graph['full_rank']]*2)
                self.assertEqual(fields['training_ranks'], [graph['training_rank']]*2)
                self.assertEqual(fields['crib_ranks'], [graph['crib_rank']]*2)
                for a, b in zip(graph['outcomes'], fields['outcomes']):
                    self.assertEqual((a['training_fits'], a['joint_fits']), (b['training_fits'], b['joint_fits']))

    def test_independent_two_layer_encoder_on_spiral_plants(self):
        rng = Random(44013)
        truth = (ascii_uppercase*4)[:97]
        cribs = [(i, truth[i-1]) for i in list(range(22, 35))+list(range(64, 75))]
        for width, corner, clockwise in ((7, 0, True), (12, 1, False)):
            route = tuple(walker(97, width, corner, clockwise))
            for periods in ((4, 7), (7, 7)):
                first, second = ([rng.randrange(26) for _ in range(p)] for p in periods)
                for convention, (plain, cipher, sign) in enumerate(CONVENTIONS):
                    wheel = cycle(first)
                    before = [(-sign*plain.index(p)+next(wheel)) % 26 for p in truth]
                    permuted = [before[source] for source in route]
                    wheel = cycle(second)
                    ciphertext = ''.join(cipher[(value+next(wheel)) % 26] for value in permuted)
                    result = analyze(ciphertext, list(reversed(cribs)), route, periods)['outcomes'][convention]
                    self.assertTrue(result['training_fits'])
                    self.assertTrue(result['joint_fits'])
                    self.assertFalse(result['holdout_conflicts'])
                    self.assertTrue(all(p == '?' or p == t for p, t in zip(result['forced_mask'], truth)))
                    if result['distinct_full_shifts'] == 1:
                        self.assertEqual(result['particular_reading'], truth)

    def test_isolated_vertices_predictions_and_cycle_certificate(self):
        graph = PhaseGraph([(0, 2), (1, 2)], 4)
        self.assertEqual(graph.rank, 2)
        self.assertIsNone(graph.conflict([7, 19]))
        self.assertEqual(graph.predictions([(0, 2), (1, 2), (1, 3)], [7, 19]), [7, 19, None])
        edges = [(0, 2), (1, 2), (1, 3), (0, 3)]
        graph = PhaseGraph(edges, 4)
        values = [7, 19, 5, 21]
        certificate = graph.conflict(values)
        self.assertIsNotNone(certificate)
        columns = [0]*4
        for edge, weight in certificate['weighted_edges']:
            left, right = edges[edge]
            columns[left] += weight
            columns[right] -= weight
        self.assertEqual(columns, [0]*4)
        self.assertEqual(sum(weight*values[edge] for edge, weight in certificate['weighted_edges']) % 26,
                         certificate['nonzero_residue_mod26'])
