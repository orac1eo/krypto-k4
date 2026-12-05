import unittest

from fourgram_model import score
from independent_wheels import components_for
from periods import DEFAULT_INPUT, read_cribs
from two_carry_component_search import optimize as component_optimize
from two_carry_search import optimize as fixed_optimize
from two_carry_wheels import complete_alphabets, model


class FourgramSearchTests(unittest.TestCase):
    def setUp(self):
        self.ciphertext, self.cribs = read_cribs(DEFAULT_INPUT)
        self.setting = (12, 67, 1, 22, 15)
        components, _ = model(components_for(self.ciphertext, self.cribs), *self.setting[:2])
        self.alphabets = complete_alphabets(components, self.setting[2:])

    def test_previous_trigram_search_results_are_preserved(self):
        fixtures = [
            (fixed_optimize, -298407,
             'KJUDBRILVOKYEEOYANQBHEASTNORTHEASTKVJCXRMWINDWSTZZJHHYSOEFHUMAWBERLINCLOCKWRDYABMNRQXANDHZJULUEAO'),
            (component_optimize, -291908,
             'KJUDARILZOPYEEOYANGBJEASTNORTHEASTKZQCMROWINUWSTVVJPHYGOEYJUPAWBERLINCLOCKTRDYABPSXGMANTHRQLAUNGO'),
        ]
        for optimizer, value, text in fixtures:
            result = optimizer(self.ciphertext, self.cribs, self.setting, self.alphabets,
                               seed=17013, restarts=1, proposals=50)
            self.assertEqual((result['score'], result['reading']), (value, text))

    def test_fourgram_objective_matches_independent_scorer(self):
        known = {i-1 for i, _ in self.cribs}
        for optimizer in (fixed_optimize, component_optimize):
            result = optimizer(self.ciphertext, self.cribs, self.setting, self.alphabets,
                               seed=17013, restarts=1, proposals=50, order=4)
            self.assertEqual(result['score'], score(result['reading'], known))
            self.assertTrue(all(result['reading'][i-1] == p for i, p in self.cribs))
