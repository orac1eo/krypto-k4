import unittest
from itertools import permutations, product

from periods import DEFAULT_INPUT, classify, read_cribs
from substitution import first_conflict, predictions


class PeriodTests(unittest.TestCase):
    def test_transposition_witness(self):
        text, cribs = read_cribs(DEFAULT_INPUT)
        self.assertEqual([i for i, c in enumerate(text, 1) if c == "E"], [45, 93])
        self.assertEqual([i for i, p in cribs if p == "E"], [22, 31, 65])

    def test_vigenere_known_answer(self):
        observations = enumerate(zip("ATTACKATDAWN", "LXFOPVEFRNHR"), 1)
        shifts = [(i, (ord(c) - ord(p)) % 26) for i, (p, c) in observations]
        self.assertEqual(classify(shifts, 5)[0], "compatible with a repeated residue")
        self.assertEqual(classify(shifts, 4)[0], "excluded")
        self.assertEqual(classify(shifts, 12)[0], "no repeated residue")

    def test_partial_permutations_against_enumeration(self):
        # Three observed positions on a binary alphabet let us enumerate every
        # table and every completion, including forced letters in the gap.
        text = "ABBABA"
        observed = [1, 3, 6]
        for period in range(1, 5):
            tables = product(permutations("AB"), repeat=period)
            plaintexts = [
                "".join(table[i % period]["AB".index(c)] for i, c in enumerate(text))
                for table in tables
            ]
            for letters in product("AB", repeat=len(observed)):
                known = [(i, p, text[i - 1]) for i, p in zip(observed, letters)]
                fits = [s for s in plaintexts if all(s[i - 1] == p for i, p, _ in known)]
                self.assertEqual(first_conflict(known, period) is None, bool(fits))
                if fits:
                    for i, p in predictions(text, known, period).items():
                        self.assertNotIn(i, observed)
                        self.assertEqual({s[i - 1] for s in fits}, {p})
