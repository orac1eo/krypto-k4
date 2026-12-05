import unittest

from wheel_controls import encode
from wheels import alphabet_for, decode, shift


class WheelControlsTests(unittest.TestCase):
    def test_literal_wheel_counter_and_planted_alphabet(self):
        alphabet = 'KRYPTOSABCDEFGHIJLMNQUVWXZ'
        plain = alphabet * 4
        for q in range(1, 8):
            for offset in range(q):
                parameters = q, offset, 3, 7, 11
                ciphertext = encode(plain, alphabet, parameters)
                self.assertEqual(decode(ciphertext, parameters, alphabet), plain)
                for i, (p, c) in enumerate(zip(plain, ciphertext)):
                    self.assertEqual((alphabet.index(c) - alphabet.index(p)) % 26,
                                     shift(i, *parameters))
                observations = [(i, p, c) for i, (p, c) in enumerate(zip(plain, ciphertext))]
                fitted = alphabet_for(observations, parameters)
                self.assertIsNotNone(fitted)
                self.assertEqual(decode(ciphertext, parameters, fitted), plain)
