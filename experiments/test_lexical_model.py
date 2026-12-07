from collections import defaultdict
from itertools import product
import unittest

from lexical_model import LexicalModel


class LexicalModelTests(unittest.TestCase):
    def test_stationary_probability_against_literal_token_streams(self):
        counts = {'A': 2, 'AB': 1, 'BBA': 1}
        total = sum(counts.values())
        mean = sum(len(word) * count for word, count in counts.items()) / total
        model = LexicalModel(counts, 'AB', escape=0)
        for size in range(1, 6):
            expected = defaultdict(float)

            def extend(prefix, mass):
                if len(prefix) >= size:
                    expected[prefix[:size]] += mass
                    return
                for word, count in counts.items():
                    extend(prefix + word, mass * count / total)

            for word, count in counts.items():
                for offset in range(len(word)):
                    extend(word[offset:], count / (total * mean))
            self.assertAlmostEqual(sum(expected.values()), 1)
            for letters in product('AB', repeat=size):
                text = ''.join(letters)
                self.assertAlmostEqual(model.probability(text), expected[text])

    def test_escape_normalization_and_uniform_limit(self):
        for escape in (0.01, 1.0):
            model = LexicalModel({'A': 2, 'ABA': 1}, 'AB', escape=escape)
            for size in range(1, 7):
                probabilities = [model.probability(''.join(letters)) for letters in product('AB', repeat=size)]
                self.assertAlmostEqual(sum(probabilities), 1)
                if escape == 1:
                    for probability in probabilities:
                        self.assertAlmostEqual(probability, 2 ** -size)
