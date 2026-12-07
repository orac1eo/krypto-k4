import json
from itertools import permutations
from random import Random
from string import ascii_uppercase
import unittest

from keyed_spiral_periodic import composed_route, complete_readings
from material_clue import CONVENTIONS
from periods import DEFAULT_INPUT
from spiral_phase_graph import analyze
from test_spiral_periodic_keys import walker


def literal_encrypt(truth, order, first, second, convention):
    plain, cipher, sign = CONVENTIONS[convention]
    shifted = [(-sign*plain.index(ch)+first[i % len(first)]) % 26 for i, ch in enumerate(truth)]
    walked = [shifted[i] for i in walker(len(truth), 12, 1, True)]
    rows = [walked[i:i+8] for i in range(0, len(walked), 8)]
    output = [row[column] for column in order for row in rows if column < len(row)]
    return ''.join(cipher[(v+second[j % len(second)]) % 26] for j, v in enumerate(output))


class KeyedSpiralTests(unittest.TestCase):
    def test_independent_ragged_encoder_and_all_conventions(self):
        rng = Random(47013)
        truth = ''.join(rng.choice(ascii_uppercase) for _ in range(97))
        cribs = [(i, truth[i-1]) for i in list(range(22, 35))+list(range(64, 75))]
        order = [6, 2, 4, 7, 0, 3, 1, 5]
        for q in (1, 4, 5, 6, 7):
            first, second = [rng.randrange(26) for _ in range(9)], [rng.randrange(26) for _ in range(q)]
            for convention in range(8):
                ciphertext = literal_encrypt(truth, order, first, second, convention)
                route = composed_route(97, order)
                result = analyze(ciphertext, cribs, route, (9, q))['outcomes'][convention]
                self.assertTrue(result['joint_fits'])
                self.assertTrue(all(p == '?' or p == t for p, t in zip(result['forced_mask'], truth)))
                readings = complete_readings(ciphertext, cribs, route, (9, q), convention)
                if readings is not None:
                    self.assertEqual(len(readings), result['distinct_full_shifts'])
                    self.assertIn(truth, [r['reading'] for r in readings])

    def test_pk9_column_order_recovered_without_disclosed_column_key(self):
        fixture = json.loads(DEFAULT_INPUT.with_name('ctf-late-solutions.json').read_text())
        record = next(r for r in fixture['records'] if r['puzzle'] == 'PK9')
        truth, ciphertext = record['plaintext'], record['ciphertext']
        alphabet = fixture['alphabet']
        convention = next(i for i, (p, c, s) in enumerate(CONVENTIONS) if p == c == alphabet and s == -1)
        order = tuple(sorted(range(8), key=lambda i: ('BEAMWORK'[i], i)))
        first = [alphabet.index(ch) for ch in 'CLEPSYDRA']
        self.assertEqual(literal_encrypt(truth, order, first, [0], convention), ciphertext)
        cribs = [(i, truth[i-1]) for i in list(range(22, 35))+list(range(64, 75))]
        fitted_orders, recovered_orders = [], []
        for candidate in permutations(range(8)):
            route = composed_route(144, candidate)
            result = analyze(ciphertext, cribs, route, (9, 1))['outcomes'][convention]
            if result['joint_fits']:
                fitted_orders.append(candidate)
                readings = complete_readings(ciphertext, cribs, route, (9, 1), convention)
                if readings is not None and truth in [r['reading'] for r in readings]:
                    recovered_orders.append(candidate)
        self.assertEqual(fitted_orders, [order])
        self.assertEqual(recovered_orders, [order])
        print('PK9 withheld-order control:', len(fitted_orders), 'fitting orders;',
              len(recovered_orders), 'recover the full reference')
