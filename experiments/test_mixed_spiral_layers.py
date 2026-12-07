import unittest
from itertools import cycle
from string import ascii_uppercase

from material_clue import CONVENTIONS
from mixed_spiral_layers import scan
from periods import ALPHABETS
from test_spiral_periodic_keys import walker


class MixedSpiralTests(unittest.TestCase):
    def test_full_driver_retains_independently_encoded_positive_case(self):
        truth = (ascii_uppercase*4)[:97]
        ordinary, keyed = ALPHABETS.values()
        first, second = (2, 9, 17, 5), (3, 1, 14, 22, 6, 11, 19)
        wheel = cycle(first)
        intermediate = [ordinary[(ordinary.index(c)+next(wheel)) % 26] for c in truth]
        route = tuple(walker(97, 12, 1, True))
        wheel = cycle(second)
        ciphertext = ''.join(keyed[(keyed.index(intermediate[i])+next(wheel)) % 26] for i in route)
        cribs = [(i, truth[i-1]) for i in list(range(22, 35))+list(range(64, 75))]
        result = scan(ciphertext, cribs, {route: (12, 1, True, False, False)})
        expected = [row for row in result['survivors']
                    if row['periods'] == (4, 7) and row['conversion'] == 'ordinary-to-keyed'
                    and row['convention'] == CONVENTIONS.index((ordinary, keyed, -1))]
        self.assertEqual(len(expected), 1)
        for component in expected[0]['components']:
            self.assertIn(tuple(first[i] for i in component['slots']), component['assignments'])
        self.assertEqual(result['summary']['settings'], 256)
        self.assertGreater(result['summary']['complete_key_assignments'], 0)
