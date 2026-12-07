import unittest
from itertools import product
from string import ascii_uppercase
from random import Random
from shutil import which

from phased_keyword_wheels import coefficients, complete_keyword_hits, patterns, prepare, run
from periods import ALPHABETS, DEFAULT_INPUT, read_cribs


class PhasedKeywordTests(unittest.TestCase):
    @unittest.skipUnless(which('g++'), 'native phase audit requires a C++17 compiler')
    def test_all_small_phases_against_direct_nonunit_enumeration(self):
        alphabets = [ascii_uppercase, ALPHABETS['KRYPTOS'][::-1]]
        truth = 'ABACABADABRA'
        # Two clocks: q=1, offset=0 and q=2, offset=1. All three coefficients are nonunits.
        plain, cipher = alphabets
        state = 11
        output = []
        for i, p in enumerate(truth):
            if i:
                state += 2 + 4 + (6 if (i+1) % 2 == 0 else 0)
            output.append(cipher[(plain.index(p)+state) % 26])
        ciphertext = ''.join(output)
        cribs = list(enumerate(truth, 1))
        counts, hits, vectors = run(ciphertext, cribs, alphabets, maximum_period=2)
        expected = set()
        for first, (_, v) in enumerate(vectors):
            for second in range(first, len(vectors)):
                w = vectors[second][1]
                for a, b, d in product(range(26), repeat=3):
                    shifts = [(a*i+b*v[i]+d*w[i]) % 26 for i in range(len(truth))]
                    for index, alphabet in enumerate(alphabets):
                        values = {}
                        consistent = True
                        for i, p in enumerate(truth):
                            required = (alphabet.index(p)+shifts[i]) % 26
                            previous = values.setdefault(ciphertext[i], required)
                            if previous != required:
                                consistent = False
                                break
                        if consistent:
                            expected.add((first, second, a, b, d, index))
        self.assertEqual(set(hits), expected)
        self.assertEqual(counts['plaintext_alphabet_matches'], len(expected))
        witnesses = complete_keyword_hits(ciphertext, cribs, alphabets, vectors, hits)
        planted = [w for w in witnesses if w['first_clock'] == (1, 0) and w['second_clock'] == (2, 1)
                   and w['coefficients'] == [2, 4, 6] and w['alphabets'] == alphabets]
        self.assertEqual(len(planted), 1)
        self.assertEqual(planted[0]['constant'], 11)
        self.assertEqual(planted[0]['reading'], truth)

    def test_larger_periods_are_represented_by_single_jump_patterns(self):
        length = 97
        vectors = {vector for _, vector in patterns(length)}
        for period in (98, 137, 1000):
            for offset in range(period):
                vector = tuple((i+offset)//period for i in range(length))
                self.assertIn(vector, vectors)

    def test_sampled_cycle_kernels_against_all_modulo_26_triples(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        _, signatures, _, linear, _, _ = prepare(ciphertext, cribs, [ascii_uppercase])
        selected = Random(34013).sample(list(product(signatures, repeat=2)), 16)
        for first, second in selected:
            rows = list(zip(linear, first, second))
            expected = {triple for triple in product(range(26), repeat=3)
                        if all(sum(a * b for a, b in zip(triple, row)) % 26 == 0 for row in rows)}
            self.assertEqual(set(coefficients(linear, first, second)), expected)
