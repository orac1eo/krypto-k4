import unittest
from string import ascii_uppercase

from component_connectivity import distances, legal_placements, neighbors, placement
from two_carry_component_search import translate


class ComponentConnectivityTests(unittest.TestCase):
    def test_quotient_edges_match_literal_translations(self):
        ranked = [{(0, p): 0, (1, c): 0} for p, c in zip('ABC', 'DEF')]
        legal = legal_placements(ranked)
        self.assertEqual(legal, {(a, b) for a in range(1, 26) for b in range(1, 26) if a != b})
        alphabets = (ascii_uppercase, 'DEF' + ''.join(c for c in ascii_uppercase if c not in 'DEF'))
        observed = (set('ABC'), set('DEF'))
        start = placement(ranked, alphabets)
        literal = set()
        for component in ranked:
            for delta in range(1, 26):
                result = translate(alphabets, component, observed, delta)
                if result is not None:
                    literal.add(placement(ranked, result))
        self.assertEqual(set(neighbors(start, legal)), literal)
        found = distances(start, legal)
        self.assertEqual(len(found), 600)
        self.assertEqual(found[(24, 25)], 1)
