import unittest
from string import ascii_uppercase

from periods import ALPHABETS, DEFAULT_INPUT, read_cribs
from route_transfer import two_turn_route
from worksheet_phased_wheels import audit_input, observations, repeated_equations


def literal_turn(items, width):
    rows = [items[start:start + width] for start in range(0, len(items), width)]
    return [row[column] for column in range(width) for row in reversed(rows) if column < len(row)]


class WorksheetPhasedTests(unittest.TestCase):
    def test_planted_clocks_with_literal_worksheet_encoding(self):
        _, public = read_cribs(DEFAULT_INPUT)
        truth = (ascii_uppercase * 4)[:97]
        cipher_alphabet = ascii_uppercase[::-1]
        shifts = []
        state = 11
        for i in range(97):
            if i:
                state += 2 + (4 if (i + 3) % 7 == 0 else 0) + (6 if (i + 5) % 11 == 0 else 0)
            shifts.append(state % 26)
        cribs = [(i, truth[i - 1]) for i, _ in public]
        for widths in ((42, 14), (14, 42)):
            route = two_turn_route(97, *widths)
            literal = literal_turn(literal_turn(list(range(97)), widths[0]), widths[1])
            self.assertEqual(route, literal)
            for order in ('shift-first', 'route-first'):
                for alphabet in ALPHABETS.values():
                    text = list(truth)
                    if order == 'route-first':
                        text = literal_turn(literal_turn(text, widths[0]), widths[1])
                    encoded = [cipher_alphabet[(alphabet.index(p) + shift) % 26]
                               for p, shift in zip(text, shifts)]
                    if order == 'shift-first':
                        encoded = literal_turn(literal_turn(encoded, widths[0]), widths[1])
                    rows = observations(''.join(encoded), cribs, route, order)
                    for clock, plain, cipher in rows:
                        self.assertEqual(cipher_alphabet.index(cipher), (alphabet.index(plain) + shifts[clock]) % 26)
                    equations = repeated_equations(rows, alphabet)
                    self.assertTrue(equations)
                    for first, second, required in equations:
                        self.assertEqual((shifts[first] - shifts[second]) % 26, required)
                    lines = audit_input(97, rows).splitlines()
                    self.assertEqual(list(map(int, lines[0].split())), [97, len(equations), 2])
                    self.assertEqual(len(lines), len(equations) + 3)
