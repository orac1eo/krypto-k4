import unittest
from itertools import permutations, product

from periods import DEFAULT_INPUT, read_cribs
from word_routes import anagram_fit, letter_options, reversal_fit, verify_anagram_fit


def exhaustive_routes(length, limit, reverse_only):
    """Generate explicit cell permutations by cutting every possible partition."""
    for bits in range(1 << (length - 1)):
        cuts = [0] + [i for i in range(1, length) if bits & (1 << (i - 1))] + [length]
        if any(b - a > limit for a, b in zip(cuts, cuts[1:])):
            continue
        routes = []
        for a, b in zip(cuts, cuts[1:]):
            cells = tuple(range(a, b))
            routes.append((cells[::-1],) if reverse_only else permutations(cells))
        for blocks in product(*routes):
            yield tuple(i for block in blocks for i in block)


def exhaustive_fit(text, cribs, routes):
    for route in routes:
        pairs = {(p, text[route[i - 1]]) for i, p in cribs}
        if len(pairs) == len({p for p, _ in pairs}) == len({c for _, c in pairs}):
            return True
    return False


class WordRoutesTests(unittest.TestCase):
    def test_twenty_of_the_k4_letters_in_one_reversal(self):
        text, cribs = read_cribs(DEFAULT_INPUT)
        letters = list(text)
        for start, end in ((14, 22), (25, 26), (27, 29), (31, 33),
                           (34, 39), (44, 65), (67, 69), (72, 97)):
            letters[start - 1:end] = reversed(letters[start - 1:end])
        table = dict(zip("ABCEHIKLNORST", "KEASNTCZVRPGQ"))
        self.assertEqual(len(set(table.values())), len(table))
        self.assertEqual([i for i, plain in cribs if letters[i - 1] != table[plain]],
                         [23, 24, 67, 70])

    def test_both_solvers_against_explicit_permutations(self):
        # The unobserved middle cell allows a valid block to cross a crib gap.
        cribs = [(1, "A"), (2, "B"), (4, "C"), (5, "A")]
        for limit in (1, 2, 3, 5):
            reverse = set(exhaustive_routes(5, limit, True))
            anagrams = set(exhaustive_routes(5, limit, False))
            for letters in product("XYZ", repeat=5):
                text = "".join(letters)
                with self.subTest(text=text, limit=limit):
                    fit = reversal_fit(text, cribs, limit)
                    self.assertEqual(fit is not None, exhaustive_fit(text, cribs, reverse))
                    witness = anagram_fit(letter_options(text, cribs, limit), limit)
                    self.assertEqual(witness is not None, exhaustive_fit(text, cribs, anagrams))
                    if witness is not None:
                        self.assertTrue(verify_anagram_fit(text, cribs, witness, limit))

    def test_planted_block_and_required_boundary(self):
        # ABCDEF -> FEDCBA within a single block, followed by a singleton A.
        # A bijection relabels FEDCBAA to ZYXWVUU.
        cribs = list(enumerate("ABCDEFA", start=1))
        text = "ZYXWVUU"
        self.assertIsNotNone(reversal_fit(text, cribs, 6))
        options = letter_options(text, cribs, 6)
        self.assertIsNotNone(anagram_fit(options, 6, required_cuts=1 << 5))
        self.assertIsNone(anagram_fit(options, 6, required_cuts=1))
        self.assertIsNone(anagram_fit(options, 6, required_cuts=1, required_joins=1))
