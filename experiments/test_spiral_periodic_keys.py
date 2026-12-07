import unittest
from itertools import cycle
from random import Random
from string import ascii_uppercase

from ctf_late_solutions import spiral_route
from material_clue import CONVENTIONS
from periodic_key_sums import PRIMARY
from spiral_periodic_keys import analyze, routes, spiral
from worksheet_phased_wheels import observations


def walker(length, width, corner, clockwise):
    height = (length + width - 1) // width
    r, c = [(0, 0), (0, width-1), (height-1, width-1), (height-1, 0)][corner]
    directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    direction = corner if clockwise else (corner + 1) % 4
    seen, result = set(), []
    for _ in range(width * height):
        seen.add((r, c))
        if r * width + c < length:
            result.append(r * width + c)
        dr, dc = directions[direction]
        nr, nc = r + dr, c + dc
        if not (0 <= nr < height and 0 <= nc < width) or (nr, nc) in seen:
            direction = (direction + (1 if clockwise else -1)) % 4
            dr, dc = directions[direction]
        r, c = r + dr, c + dc
    return tuple(result)


class SpiralPeriodicTests(unittest.TestCase):
    def test_published_complete_rectangle_route(self):
        self.assertEqual(spiral(144, 12, 1, True), tuple(spiral_route(144, 12)))

    def test_shells_match_independent_turning_walk(self):
        for width in range(2, 97):
            for corner in range(4):
                for clockwise in (False, True):
                    expected = walker(97, width, corner, clockwise)
                    self.assertEqual(spiral(97, width, corner, clockwise), expected)
                    self.assertEqual(sorted(expected), list(range(97)))

    def test_independent_encryption_both_layer_orders(self):
        rng = Random(40013)
        truth = (ascii_uppercase * 4)[:97]
        route = walker(97, 12, 1, True)
        inverse = sorted(range(97), key=route.__getitem__)
        for periods in ((7,), PRIMARY):
            wheels = [cycle([rng.randrange(26) for _ in range(q)]) for q in periods]
            shifts = [sum(next(w) for w in wheels) % 26 for _ in truth]
            for route in (route, inverse):
                for index, (plain, cipher, sign) in enumerate(CONVENTIONS):
                    for order in ('shift-first', 'route-first'):
                        ciphertext = ''.join(cipher[(shifts[src if order == 'shift-first' else dest]
                                                    - sign * plain.index(truth[src])) % 26]
                                             for dest, src in enumerate(route))
                        cribs = [(i, truth[i-1]) for i in list(range(22, 35)) + list(range(64, 75))]
                        outcome = analyze(observations(ciphertext, cribs, route, order), periods)[index]
                        self.assertTrue(outcome['training'])
                        self.assertTrue(outcome['joint'])
                        self.assertFalse(outcome['marginal_conflict'])


if __name__ == '__main__':
    unittest.main()
