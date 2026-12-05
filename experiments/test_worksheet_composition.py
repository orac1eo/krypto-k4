"""Check worksheet clock order and the constraints supporting the lone K4 fit."""

import unittest
from string import ascii_uppercase

from periods import DEFAULT_INPUT, read_cribs
from worksheet_composition import Layout, decode, encrypt, fit, solutions


class WorksheetCompositionTests(unittest.TestCase):
    def test_clock_order(self):
        # After skipping phase 2 at position 3, the shifts are 0, 1, 0, 1, 2, 0. A non-involutive route distinguishes the two orders.
        route = (2, 0, 5, 1, 3, 4)
        key = (0, 1, 2)
        convention = (ascii_uppercase, ascii_uppercase, -1)
        plain = 'ABCDEF'
        for order, cipher in [('shift-first', 'CAFCEG'),
                              ('route-first', 'CBFCFE')]:
            layout = Layout('test', route, order, 3, 2)
            self.assertEqual(encrypt(plain, layout, convention, key), cipher)
            self.assertEqual(decode(cipher, layout, convention, key), plain)
            self.assertEqual(fit(cipher, enumerate(plain, 1), layout, convention), key)

    def test_k4_fit(self):
        cipher, cribs = read_cribs(DEFAULT_INPUT)
        [(layout, convention, partial)] = solutions(cipher, cribs)
        self.assertEqual((layout.route_name, layout.order, layout.period, layout.hole),
                         ('14-42', 'shift-first', 26, 73))
        self.assertEqual([i for i, v in enumerate(partial) if v is None], [8, 9, 10])
        reading = decode(cipher, layout, convention, partial)
        self.assertEqual(reading.count('?'), 12)
        self.assertTrue(all(reading[p - 1] == letter for p, letter in cribs))
        self.assertEqual(len(cribs) - (26 - partial.count(None)), 1)


if __name__ == '__main__':
    unittest.main()
