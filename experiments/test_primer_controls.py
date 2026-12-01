"""Count small Gromark models by enumerating complete alphabet pairs."""

import unittest
from collections import Counter
from itertools import permutations, product
from math import factorial

from gromark import mixed_components
from primer_controls import rank_assignment_count


class RankAssignmentTests(unittest.TestCase):
    def test_complete_key_counts(self):
        alphabet = "ABCD"
        plain = "ABA"
        digits = (0, 1, 2)
        keys = list(permutations(alphabet))
        observed = Counter()
        for p, c in product(keys, repeat=2):
            ciphertext = "".join(c[(p.index(x) + d) % len(c)] for x, d in zip(plain, digits))
            observed[ciphertext] += 1
        for symbols in product(alphabet, repeat=len(plain)):
            cipher = "".join(symbols)
            pieces = mixed_components(zip(plain, cipher, digits), size=4)
            count = rank_assignment_count(pieces, size=4)
            completions = factorial(4 - len(set(plain))) * factorial(4 - len(set(cipher)))
            self.assertEqual(count * completions, observed[cipher], cipher)


if __name__ == "__main__":
    unittest.main()
