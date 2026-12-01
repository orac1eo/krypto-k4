import json
import unittest
from itertools import permutations, product
from pathlib import Path

from k3 import column_route, encrypt
from modular_routes import equalities, modular_route
from periods import ALPHABETS, DEFAULT_INPUT, classify, read_cribs
from route_transfer import minimum_exceptions, shift_observations, two_turn_route
from substitution_routes import maximum_matches, worksheet_routes


class RouteTests(unittest.TestCase):
    def test_k3_known_answer_and_punctuation(self):
        path = Path(__file__).resolve().parents[1] / "data" / "k3.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(encrypt(record["plaintext"]), record["ciphertext"])
        self.assertEqual(len(record["ciphertext"]), 336)
        with self.assertRaises(ValueError):
            encrypt(record["plaintext"] + record["following_punctuation"])

    def test_worksheet_order_and_modular_equivalence(self):
        route = two_turn_route(336, 42, 14)
        self.assertEqual(route, two_turn_route(336, 14, 42))
        self.assertEqual(route, modular_route(336, 251))
        self.assertNotEqual(two_turn_route(97, 42, 14), two_turn_route(97, 14, 42))
        self.assertEqual(column_route(7, 3), [6, 3, 0, 4, 1, 5, 2])

    def test_equal_plaintext_witness(self):
        text, cribs = read_cribs(DEFAULT_INPUT)
        plain = dict(cribs)
        self.assertEqual((plain[26], plain[69]), ("N", "N"))
        routes = list(worksheet_routes(len(text)))
        self.assertEqual(len(routes), 44)
        for name, destination in routes:
            with self.subTest(route=name):
                self.assertNotEqual(text[destination[25]], text[destination[68]])

    def test_letter_assignment_against_every_table(self):
        plain = "AABCC"
        alphabet = "ABC"
        for cipher in product(alphabet, repeat=len(plain)):
            pairs = list(zip(plain, cipher))
            expected = max(
                sum(table[alphabet.index(p)] == c for p, c in pairs)
                for table in permutations(alphabet)
            )
            self.assertEqual(maximum_matches(pairs), expected)

    def test_minimum_local_key_changes(self):
        observations = [(1, 4), (2, 9), (3, 4), (4, 7), (5, 2)]
        expected = min(
            sum(key[(i - 1) % 2] != shift for i, shift in observations)
            for key in product(range(26), repeat=2)
        )
        self.assertEqual(minimum_exceptions(observations, 2), expected)

    def test_shift_recovery_in_both_orders(self):
        # A non-self-inverse permutation distinguishes the two alignments.
        route = [2, 5, 0, 6, 3, 1, 4]
        plain = "ENCRYPT"
        plain_alphabet = ALPHABETS["KRYPTOS"]
        cipher_alphabet = ALPHABETS["A-Z"]
        key = [9, 4, 2]
        cribs = list(enumerate(plain, 1))
        for order in ("shift-first", "route-first"):
            for sign in (-1, 1):
                ciphertext = []
                for j, i in enumerate(route):
                    shift = key[(i if order == "shift-first" else j) % len(key)]
                    c = (shift - sign * plain_alphabet.index(plain[i])) % 26
                    ciphertext.append(cipher_alphabet[c])
                obs = shift_observations(
                    ciphertext, cribs, route, order, plain_alphabet, cipher_alphabet, sign
                )
                for pos, k in obs:
                    self.assertEqual(k, key[(pos - 1) % len(key)])
                pairs = equalities([pos for pos, _ in obs], len(key))
                self.assertEqual(len(pairs), len(plain) - len(key))
                self.assertTrue(all(obs[i][1] == obs[j][1] for i, j in pairs))
                self.assertEqual(classify(obs, len(key))[0], "compatible with a repeated residue")
