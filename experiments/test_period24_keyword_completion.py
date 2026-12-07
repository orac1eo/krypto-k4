from itertools import cycle, product
from random import Random
from shutil import which
from string import ascii_uppercase
import unittest

from fourgram_model import fourgram_table, score
from period24_keyword_completion import prepare, run_factors, run_jobs


@unittest.skipUnless(which('g++'), 'A C++17 compiler is required')
class Period24CompletionTests(unittest.TestCase):
    def test_random_factors_against_complete_small_domain_enumeration(self):
        rng = Random(55014)
        cases, expected = [], []
        for domain in (2, 3, 4):
            for trial in range(20):
                variables = 5
                factors = [(0, 0, [rng.randrange(-7, 8)])]
                for width in range(1, 5):
                    for start in range(variables-width+1):
                        values = [0 if trial == 0 else rng.randrange(-7, 8) for _ in range(domain**width)]
                        factors.append((start, width, values))
                best = None
                for assignment, values in enumerate(product(range(domain), repeat=variables)):
                    total = 0
                    for start, width, table in factors:
                        index = 0
                        for value in values[start:start+width]:
                            index = index*domain+value
                        total += table[index]
                    candidate = (total, -assignment)
                    if best is None or candidate > best:
                        best = candidate
                cases.append((domain, variables, factors))
                expected.append((best[0], -best[1]))
        actual = run_factors(cases)
        self.assertEqual([(row[0], row[1]) for row in actual], expected)
        for (domain, variables, _), row in zip(cases, actual):
            self.assertEqual(row[2], sum(domain**(min(i, 3)+1) for i in range(variables)))

    def test_literal_text_control_against_every_two_slot_completion(self):
        rng = Random(55015)
        plain = 'KRYPTOSABCDEFGHIJLMNQUVWXZ'
        cipher = ascii_uppercase[::-1]
        truth = ''.join(rng.choice(ascii_uppercase) for _ in range(97))
        key = [rng.randrange(26) for _ in range(24)]
        wheel = cycle(key)
        ciphertext = ''.join(cipher[(plain.index(letter)+next(wheel)) % 26] for letter in truth)
        free = (10, 11)
        key_mask = [None if i in free else value for i, value in enumerate(key)]
        cribs = [(i+1, letter) for i, letter in enumerate(truth) if i % 24 not in free]
        job = {'plain_alphabet': plain, 'cipher_alphabet': cipher, 'ciphertext': ciphertext,
               'cribs': cribs, 'key_mask': key_mask}
        expected = None
        known = {i-1 for i, _ in cribs}
        for index, offsets in enumerate(product(range(26), repeat=2)):
            complete = key.copy()
            complete[10], complete[11] = offsets
            wheel = cycle(complete)
            text = ''.join(plain[(cipher.index(letter)-next(wheel)) % 26] for letter in ciphertext)
            candidate = (score(text, known), -index, text)
            if expected is None or candidate[:2] > expected[:2]:
                expected = candidate
        results, _ = run_jobs([job])
        self.assertEqual((results[0]['score'], results[0]['assignment_index'], results[0]['reading']),
                         (expected[0], -expected[1], expected[2]))

    def test_four_variable_letter_factor_against_complete_score_table(self):
        plain = 'KRYPTOSABCDEFGHIJLMNQUVWXZ'
        cipher = ascii_uppercase[::-1]
        ciphertext = 'TEST'
        table = fourgram_table()
        optimum = max(table)
        alternatives = []
        for word, value in enumerate(table):
            if value != optimum:
                continue
            remaining = word
            letters = ['']*4
            for position in range(3, -1, -1):
                letters[position] = ascii_uppercase[remaining % 26]
                remaining //= 26
            assignment = 0
            for observed, letter in zip(ciphertext, letters):
                assignment = assignment*26+(cipher.index(observed)-plain.index(letter)) % 26
            alternatives.append((assignment, ''.join(letters)))
        expected = min(alternatives)
        job = {'plain_alphabet': plain, 'cipher_alphabet': cipher, 'ciphertext': ciphertext,
               'cribs': [], 'key_mask': [None]*4}
        results, _ = run_jobs([job])
        self.assertEqual((results[0]['score'], results[0]['assignment_index'], results[0]['reading']),
                         (optimum, expected[0], expected[1]))


class Period24PreparationTests(unittest.TestCase):
    def test_nonconsecutive_slots_are_rejected(self):
        with self.assertRaises(ValueError):
            prepare({'key_mask': [None, 0, None], 'plain_alphabet': ascii_uppercase,
                     'cipher_alphabet': ascii_uppercase, 'ciphertext': 'ABC'})
