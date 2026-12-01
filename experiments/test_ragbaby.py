import unittest
from itertools import permutations, product

from gromark import can_pack
from ragbaby import affine_output_updates, gap_states, rank_components


class RagbabyTests(unittest.TestCase):
    def test_affine_update_with_independent_starting_tables(self):
        # H(x) = 2x + 1 on ABCDE. The second span starts with a rotated table.
        alphabet = "ABCDE"
        spans = []
        for plain, initial in (("BACAB", "CADBE"), ("EDCE", "EABCD")):
            table, cipher = initial, []
            for p in plain:
                cipher.append(table[alphabet.index(p)])
                table = "".join(alphabet[(2 * alphabet.index(c) + 1) % 5] for c in table)
            spans.append((plain, "".join(cipher)))
        self.assertIn((2, 1), affine_output_updates(spans, alphabet)[1])

    def test_gap_against_individual_boundaries(self):
        for distance in range(9):
            by_steps = {(17, 4)}
            for _ in range(distance):
                by_steps = {new for w, j in by_steps for new in ((w, j + 1), (w + 1, 1))}
            self.assertEqual(set(gap_states(17, 4, distance)), by_steps)

    def test_mixed_ranks_against_permutations(self):
        letters = "ABCD"
        pairs = ("AB", "BC", "DA")
        alphabets = list(permutations(letters))
        for shifts in product(range(4), repeat=len(pairs)):
            equations = [(p, c, d) for (p, c), d in zip(pairs, shifts)]
            direct = any(all((a.index(c) - a.index(p)) % 4 == d for p, c, d in equations)
                         for a in alphabets)
            pieces = rank_components(equations, 4)
            self.assertEqual(pieces is not None and can_pack(pieces, 4), direct)


if __name__ == "__main__":
    unittest.main()
