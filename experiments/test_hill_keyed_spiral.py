from itertools import product
from random import Random
from string import ascii_uppercase
import unittest

from ctf_late_solutions import hill
from field_factorization import PrimeFactor
from hill_keyed_spiral import analyze_route, determinant, invertible_rows
from keyed_spiral_periodic import composed_route
from periods import ALPHABETS, DEFAULT_INPUT, read_cribs
from test_spiral_periodic_keys import walker


def literal_encrypt(text, matrix, bias, plain, cipher, order):
    numbers = [plain.index(letter) for letter in text]
    transformed = []
    for start in range(0, len(numbers)-len(numbers) % 3, 3):
        for row in range(3):
            value = bias[row]
            for column in range(3):
                value += matrix[row][column]*numbers[start+column]
            transformed.append(value % 26)
    transformed.extend(numbers[len(transformed):])
    walked = [transformed[i] for i in walker(len(text), 12, 1, True)]
    rows = [walked[i:i+8] for i in range(0, len(walked), 8)]
    return ''.join(cipher[row[column]] for column in order for row in rows if column < len(row))


class HillKeyedSpiralTests(unittest.TestCase):
    def test_independent_literal_controls_and_singleton(self):
        rng = Random(53013)
        truth = ''.join(rng.choice(ascii_uppercase) for _ in range(97))
        positions = list(range(22, 35)) + list(range(64, 75))
        cribs = [(i, truth[i-1]) for i in positions]
        order = (6, 2, 4, 7, 0, 3, 1, 5)
        matrix = [[1, 0, 0], [7, 3, 0], [4, 11, 5]]
        self.assertEqual(determinant(matrix), 15)
        for affine, plain_name, cipher_name in product((False, True), ALPHABETS, ALPHABETS):
            plain, cipher = ALPHABETS[plain_name], ALPHABETS[cipher_name]
            bias = [2, 9, 17] if affine else [0]*3
            ciphertext = literal_encrypt(truth, matrix, bias, plain, cipher, order)
            route = composed_route(97, order)
            result = next(row for row in analyze_route(ciphertext, list(reversed(cribs)), route)
                          if row['plain_alphabet'] == plain_name and row['cipher_alphabet'] == cipher_name
                          and row['affine'] == affine)
            self.assertTrue(result['training_fits'])
            self.assertTrue(result['joint_linear_fits'])
            self.assertTrue(result['invertible_fits'])
            if result['linear_free_dimensions'] == [0, 0]:
                self.assertEqual(result['witness']['reading'], truth)
            else:
                self.assertTrue(all(result['witness']['reading'][i-1] == ch for i, ch in cribs))
            self.assertEqual(result['witness']['reading'][-1], truth[-1])
            self.assertEqual(cipher.index(ciphertext[route.index(96)]), plain.index(truth[96]))

    def test_generator_invertibility_against_raw_row_enumeration(self):
        rng = Random(53014)
        for prime in (2, 3):
            for affine in (False, True):
                width = 3+affine
                for _ in range(12):
                    factors, values, feasible = [], [], []
                    for _ in range(3):
                        coefficients = [[rng.randrange(prime) for _ in range(width)] for _ in range(2)]
                        planted = [rng.randrange(prime) for _ in range(width)]
                        rhs = [sum(a*b for a, b in zip(row, planted)) % prime for row in coefficients]
                        factors.append(PrimeFactor(coefficients, prime))
                        values.append(rhs)
                        feasible.append([row for row in product(range(prime), repeat=width)
                                         if all(sum(a*b for a, b in zip(equation, row)) % prime == value
                                                for equation, value in zip(coefficients, rhs))])
                    expected = any(determinant([row[:3] for row in rows]) % prime
                                   for rows in product(*feasible))
                    actual = invertible_rows(factors, values, prime)
                    self.assertEqual(actual is not None, expected)
                    if actual is not None:
                        for row, possibilities in zip(actual, feasible):
                            self.assertIn(tuple(row), possibilities)

    def test_published_hill_matrix_and_literal_rejection_certificates(self):
        alphabet = ALPHABETS['KRYPTOS']
        matrix = [[alphabet.index(ch) for ch in 'ALCHEMIST'[i:i+3]] for i in (0, 3, 6)]
        text = (ascii_uppercase*6)[:144]
        numeric = []
        for i in range(0, len(text), 3):
            block = [alphabet.index(ch) for ch in text[i:i+3]]
            numeric.extend(alphabet[sum(a*b for a, b in zip(row, block)) % 26] for row in matrix)
        self.assertEqual(''.join(numeric), hill(text, 'ALCHEMIST', False))
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        route = composed_route(97, tuple(range(8)))
        inverse = [route.index(i) for i in range(97)]
        for result in analyze_route(ciphertext, cribs, route):
            if result['invertible_fits'] or result['rejection']['stage'] == 'invertibility':
                continue
            rejection = result['rejection']
            plain, cipher = ALPHABETS[result['plain_alphabet']], ALPHABETS[result['cipher_alphabet']]
            observations = dict(cribs)
            rows, rhs = [], []
            for position in rejection['positions']:
                start = (position-1)//3*3
                rows.append([cipher.index(ciphertext[inverse[start+k]]) for k in range(3)]
                            + ([1] if result['affine'] else []))
                rhs.append(plain.index(observations[position]))
            weights, prime = rejection['weights'], rejection['prime']
            self.assertTrue(all(sum(w*row[k] for w, row in zip(weights, rows)) % prime == 0
                                for k in range(len(rows[0]))))
            self.assertEqual(sum(w*v for w, v in zip(weights, rhs)) % prime, rejection['residue'])
            self.assertNotEqual(rejection['residue'], 0)
