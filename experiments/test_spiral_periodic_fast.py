import unittest
from random import Random

from periodic_key_sums import PRIMARY
from periods import DEFAULT_INPUT, read_cribs
from spiral_periodic_fast import analyze, geometry
from spiral_periodic_keys import analyze as reference, spiral
from worksheet_phased_wheels import observations


class FastSpiralTests(unittest.TestCase):
    def test_all_outcome_fields_on_fixed_routes_and_planted_rhs(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        rng = Random(43014)
        for width, corner, clockwise in ((3, 0, False), (12, 1, True), (54, 3, True)):
            route = spiral(97, width, corner, clockwise)
            for order in ('shift-first', 'route-first'):
                rows = observations(ciphertext, cribs, route, order)
                for periods in ((1,), (7,), (26,), PRIMARY):
                    self.assertEqual(analyze(rows, periods), reference(rows, periods))
                keys = [[rng.randrange(26) for _ in range(period)] for period in PRIMARY]
                planted = [(clock, plain, chr(65+(ord(plain)-65+sum(key[clock%len(key)] for key in keys))%26))
                           for clock, plain, _ in rows]
                self.assertEqual(analyze(planted, PRIMARY), reference(planted, PRIMARY))
                self.assertTrue(any(row['joint'] for row in analyze(planted, PRIMARY)))
        self.assertGreater(geometry.cache_info().hits, 0)
