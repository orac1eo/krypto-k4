from collections import Counter, defaultdict
from itertools import product
import unittest

from bigram_lexical_model import BigramLexicalModel
from lexical_model import LexicalModel


TOKENS = ('A', 'AB', 'A', 'BBA')
COUNTS = Counter(TOKENS)
PAIRS = Counter(zip(TOKENS, TOKENS[1:] + TOKENS[:1]))


class BigramLexicalModelTests(unittest.TestCase):
    def test_literal_stationary_markov_streams(self):
        backoff = 0.1
        total = sum(COUNTS.values())
        mean = sum(len(word) * count for word, count in COUNTS.items()) / total
        model = BigramLexicalModel(COUNTS, PAIRS, 'AB', escape=0, backoff=backoff)
        for size in range(1, 6):
            expected = defaultdict(float)

            def extend(previous, prefix, mass):
                if len(prefix) >= size:
                    expected[prefix[:size]] += mass
                    return
                for word, count in COUNTS.items():
                    transition = ((1 - backoff) * PAIRS[previous, word] / COUNTS[previous]
                                  + backoff * count / total)
                    extend(word, prefix + word, mass * transition)

            for word, count in COUNTS.items():
                for offset in range(len(word)):
                    extend(word, word[offset:], count / (total * mean))
            self.assertAlmostEqual(sum(expected.values()), 1)
            for letters in product('AB', repeat=size):
                text = ''.join(letters)
                self.assertAlmostEqual(model.probability(text), expected[text])

    def test_escape_normalization_and_unigram_limit(self):
        for escape in (0, 0.01, 1):
            unigram = LexicalModel(COUNTS, 'AB', escape=escape)
            independent = BigramLexicalModel(COUNTS, PAIRS, 'AB', escape=escape, backoff=1)
            contextual = BigramLexicalModel(COUNTS, PAIRS, 'AB', escape=escape, backoff=0.1)
            for size in range(1, 7):
                probabilities = []
                for letters in product('AB', repeat=size):
                    text = ''.join(letters)
                    self.assertAlmostEqual(independent.probability(text), unigram.probability(text))
                    probabilities.append(contextual.probability(text))
                    if escape == 1:
                        self.assertAlmostEqual(probabilities[-1], 2 ** -size)
                self.assertAlmostEqual(sum(probabilities), 1)

    def test_nonstationary_counts_are_rejected(self):
        with self.assertRaises(ValueError):
            BigramLexicalModel(COUNTS, {('A', 'AB'): 1}, 'AB')
