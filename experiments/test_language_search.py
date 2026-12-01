import unittest
from random import Random

from english_model import trigram_table
from gromark_search import _gain, _indices, _swap_effects, oracle_slots, recover_slots


class LanguageSearchTests(unittest.TestCase):
    def test_every_neighbor_against_full_rescore(self):
        weights = trigram_table()
        rng = Random(9147)
        for _ in range(20):
            triples = [tuple(rng.choices(range(8), k=3)) for _ in range(40)]
            labels = rng.sample(range(26), 26)
            indices = _indices(triples, labels)
            start = sum(weights[i] for i in indices)
            for a, b, effects in _swap_effects(triples, range(10)):
                new = labels.copy()
                new[a], new[b] = new[b], new[a]
                direct = sum(weights[i] for i in _indices(triples, new))
                self.assertEqual(_gain(weights, indices, effects, labels[b] - labels[a]),
                                 direct - start)

    def test_worked_example_and_partial_final_sweep(self):
        slots = oracle_slots("NFYCKBTI", (2, 3, 4, 5, 2), "AJRXEBKSYGFPVIDOUMHQWNCLTZ")
        self.assertEqual("".join(chr(x + 65) for x in slots), "THEREARE")
        cribs = [(1, "T"), (4, "R")]
        weights = trigram_table()
        fit = recover_slots(slots, cribs, weights, seed=7, budget=11)
        self.assertEqual(fit.evaluations, 11)
        self.assertTrue(all(fit.plaintext[pos - 1] == x for pos, x in cribs))
        letters = [ord(c) - 65 for c in fit.plaintext]
        direct = sum(weights[a * 676 + b * 26 + c] for a, b, c in
                     zip(letters, letters[1:], letters[2:]))
        self.assertEqual(fit.score, direct)
