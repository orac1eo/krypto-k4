import unittest
from random import Random
from shutil import which
from string import ascii_uppercase

from phased_keyword_wheels import patterns
from rotor_conjugation import CONVENTIONS, fit, forced_reading, run


class RotorConjugationTests(unittest.TestCase):
    @unittest.skipUnless(which('g++'), 'native rotor audit requires a C++17 compiler')
    def test_independent_incremental_rotor_and_native_enumeration(self):
        truth = (ascii_uppercase * 4)[:97]
        plain, cipher = CONVENTIONS[1]
        wiring = Random(36013).sample(range(26), 26)
        q, offset, a, b, constant = 2, 1, 2, 4, 7
        state = constant
        encrypted = []
        for i, letter in enumerate(truth):
            if i:
                state += a + (b if (i+offset) % q == 0 else 0)
            output = wiring[(plain.index(letter)+state) % 26]
            encrypted.append(cipher[(output-state) % 26])
        ciphertext = ''.join(encrypted)
        cribs = [(i, truth[i-1]) for i in list(range(22, 35)) + list(range(64, 75))]
        result = run(ciphertext, cribs, maximum_period=2)
        vectors = patterns(len(truth), 2)
        expected = set()
        for pattern, (_, carry) in enumerate(vectors):
            for convention, alphabets in enumerate(CONVENTIONS):
                for x in range(26):
                    for y in range(26):
                        if fit(ciphertext, cribs, carry, x, y, alphabets) is not None:
                            expected.add((pattern, convention, x, y))
        actual = {(row['pattern'], row['convention'], row['a'], row['b']) for row in result['survivors']}
        self.assertEqual(actual, expected)
        plant = next(row for row in result['survivors'] if row['clock'] == (q, offset)
                     and row['convention'] == 1 and row['a'] == a and row['b'] == b)
        for x, y in plant['wiring']:
            self.assertEqual(y, (wiring[(x+constant) % 26]-constant) % 26)
        self.assertTrue(all(p == '?' or p == t for p, t in zip(plant['forced_reading'], truth)))

    def test_both_partial_bijection_conflicts_are_rejected(self):
        convention = (ascii_uppercase, ascii_uppercase)
        self.assertIsNone(fit('AB', [(1, 'A'), (2, 'A')], (0, 0), 0, 0, convention))
        self.assertIsNone(fit('AA', [(1, 'A'), (2, 'B')], (0, 0), 0, 0, convention))

    def test_last_unassigned_wire_is_forced(self):
        convention = (ascii_uppercase, ascii_uppercase)
        self.assertEqual(forced_reading('Z', (0,), 0, 0, convention, {i: i for i in range(25)}), 'Z')
        self.assertEqual(forced_reading('YZ', (0, 0), 0, 0, convention, {i: i for i in range(24)}), '??')
