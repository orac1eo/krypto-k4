import unittest

from component_connectivity import alphabets_for, legal_placements, ranked_components
from fourgram_model import score
from independent_wheels import components_for
from periods import DEFAULT_INPUT, read_cribs
from placement_search import refine
from two_carry_search import optimize
from two_carry_wheels import decode, model


class PlacementSearchTests(unittest.TestCase):
    def test_warm_refinement_preserves_a_supplied_candidate(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        setting = (12, 13, 2, 7, 11)
        components, _ = model(components_for(ciphertext, cribs), *setting[:2])
        ranked = ranked_components(components, setting[2:])
        state = min(legal_placements(ranked))
        alphabets = alphabets_for(ranked, state)
        reading = decode(ciphertext, setting, alphabets)
        value = score(reading, {i-1 for i, _ in cribs})
        initial = {'setting': setting, 'alphabets': alphabets, 'reading': reading, 'score': value,
                   'placement': state, 'placement_index': 0, 'schedule_index': 0, 'screen_seed': 22013}
        result = optimize(ciphertext, cribs, setting, alphabets, restarts=1,
                          proposals=1, order=4, warm_start=True)
        self.assertGreaterEqual(result['score'], value)
        refined = refine(ciphertext, cribs, [initial], keep=1, restarts=1, proposals=1)
        self.assertGreaterEqual(refined[0]['score'], value)
        self.assertEqual(refined[0]['placement'], state)
        self.assertEqual(refined[0]['screen_score'], value)
        self.assertEqual(refined[0]['score'], score(refined[0]['reading'], {i-1 for i, _ in cribs}))
