import unittest
from itertools import cycle, product
from random import Random
from string import ascii_uppercase

from interleaved_periodic_keys import routes
from material_clue import CONVENTIONS
from mixed_alphabet_layers import conversions, key_assignments, observed_rows, reading, solve_constraints
from periods import ALPHABETS
from test_spiral_periodic_keys import walker
from test_worksheet_phased_wheels import literal_turn


class MixedAlphabetTests(unittest.TestCase):
    def test_component_enumeration_matches_all_small_keys(self):
        rng = Random(45013)
        for size in (2, 3, 4):
            for _ in range(20):
                permutation = rng.sample(range(size), size)
                p, q = 3, 2
                rows = [(rng.randrange(p), rng.randrange(q), rng.randrange(size), rng.randrange(size))
                        for _ in range(rng.randrange(1, 7))]
                expected = {(first, second) for first in product(range(size), repeat=p)
                            for second in product(range(size), repeat=q)
                            if all((permutation[(base+first[x]) % size]+second[v]) % size == cipher
                                   for x, v, base, cipher in rows)}
                result = solve_constraints(rows, p, q, permutation)
                actual = list(key_assignments(result, rows, permutation, p, q))
                self.assertEqual(set(actual), expected)
                self.assertEqual(len(actual), len(expected))
                self.assertEqual(result['complete_key_assignments'], len(expected))

    def test_literal_letter_conversion_and_two_routes_recover_plants(self):
        rng = Random(45014)
        truth = (ascii_uppercase*4)[:97]
        cribs = [(i, truth[i-1]) for i in list(range(22, 35))+list(range(64, 75))]
        ordinary, keyed = ALPHABETS.values()
        pairs = {'ordinary-to-keyed': (ordinary, keyed), 'keyed-to-ordinary': (keyed, ordinary)}
        for route_name, route in routes(97).items():
            for conversion, permutation in conversions().items():
                source_alphabet, destination_alphabet = pairs[conversion]
                for convention in CONVENTIONS:
                    plain, cipher, sign = convention
                    periods = (4, 7)
                    first = [rng.randrange(26) for _ in range(periods[0])]
                    second = [rng.randrange(26) for _ in range(periods[1])]
                    wheel = cycle(first)
                    letters = [source_alphabet[(-sign*plain.index(p)+next(wheel)) % 26] for p in truth]
                    if route_name == 'spiral-12':
                        letters = [letters[i] for i in walker(97, 12, 1, True)]
                    else:
                        a, b = map(int, route_name.split('-'))
                        letters = literal_turn(literal_turn(letters, a), b)
                    wheel = cycle(second)
                    ciphertext = ''.join(cipher[(destination_alphabet.index(c)+next(wheel)) % 26] for c in letters)
                    rows = observed_rows(ciphertext, cribs, route, periods, convention)
                    result = solve_constraints(rows, *periods, permutation)
                    self.assertGreater(result['complete_key_assignments'], 0)
                    for component in result['components']:
                        self.assertIn(tuple(first[i] for i in component['slots']), component['assignments'])
                    self.assertEqual(reading(ciphertext, route, convention, permutation, first, second), truth)

    def test_conversion_has_no_nonzero_global_translation_gauge(self):
        for permutation in conversions().values():
            symmetries = [(shift, (permutation[shift]-permutation[0]) % 26)
                          for shift in range(26)
                          if len({(permutation[(i+shift) % 26]-permutation[i]) % 26 for i in range(26)}) == 1]
            self.assertEqual(symmetries, [(0, 0)])
