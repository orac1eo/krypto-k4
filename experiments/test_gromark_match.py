import unittest
from itertools import permutations, product
from random import Random
from string import ascii_uppercase

from gromark import can_pack, chain, mixed_components
from gromark_match import affine_signature, alphabet_ranks, compatible, extra_letter_support
from periods import DEFAULT_INPUT, read_cribs


class GromarkMatchTests(unittest.TestCase):
    def test_exhaustive_three_letter_alphabet(self):
        symbols = range(3)
        texts = list(product(symbols, repeat=3))
        alphabets = list(permutations(symbols))
        for plain, digits in product(texts, repeat=2):
            possible = {tuple(c[(p[x] + d) % 3] for x, d in zip(plain, digits))
                        for p, c in product(alphabets, repeat=2)}
            for cipher in texts:
                witness = alphabet_ranks(plain, cipher, digits, size=3)
                self.assertEqual(witness is not None, cipher in possible)
                if witness is not None:
                    p, c = witness
                    self.assertEqual(len(set(p.values())), len(p))
                    self.assertEqual(len(set(c.values())), len(c))
                    self.assertTrue(all((p[x] + d) % 3 == c[y]
                                        for x, y, d in zip(plain, cipher, digits)))

    def test_full_length_against_reference_graph(self):
        rng = Random(12931)
        cipher, _ = read_cribs(DEFAULT_INPUT)
        for _ in range(20):
            p = rng.sample(ascii_uppercase, 26)
            c = rng.sample(ascii_uppercase, 26)
            ds = chain(rng.choices(range(10), k=5), len(cipher))
            text = [p[(c.index(y) - d) % 26] for y, d in zip(cipher, ds)]
            self.assertTrue(compatible(text, cipher, ds))
            for index in rng.sample(range(len(cipher)), 3):
                text[index] = rng.choice(ascii_uppercase)
                groups = mixed_components(zip(text, cipher, ds))
                self.assertEqual(compatible(text, cipher, ds),
                                 groups is not None and can_pack(groups))

    def test_last_cipher_rank_forces_plaintext_collision(self):
        observations = [(p, ascii_uppercase[base + d], d)
                        for p, base in [('A', 0), ('B', 8), ('C', 16)]
                        for d in range(min(10, 25 - base))]
        # Shared cipher ranks fix A/B/C at 0/8/16, up to common rotation.
        # Only rank 25 is left for Z. Digit 9 would also put D at rank 16.
        for digit, possible in [(9, False), (8, True)]:
            plain, cipher, digits = zip(*(observations + [('D', 'Z', digit)]))
            groups = mixed_components(zip(plain, cipher, digits))
            self.assertEqual(len(groups), 2)
            self.assertEqual(can_pack(groups), possible)
            self.assertEqual(compatible(plain, cipher, digits), possible)

    def test_reversal_span(self):
        first = chain((2, 6, 7, 1, 7), 100)
        second = chain((8, 4, 3, 9, 3), 100)
        self.assertTrue(all(a + b == 10 for a, b in zip(first[:99], second[:99])))
        self.assertEqual(affine_signature(first[:99]), affine_signature(second[:99]))
        self.assertNotEqual(affine_signature(first), affine_signature(second))

    def test_extra_crib_on_repeated_cipher_letter(self):
        streams = {1: (0, 0, 0), 2: (0, 1, 0)}
        support = extra_letter_support("AAB", [(1, "X")], streams)
        self.assertEqual(support[2]["X"], (1,))
        self.assertEqual({support[2][p] for p in ascii_uppercase if p != "X"}, {(2,)})
        self.assertEqual(support[3]["X"], ())
