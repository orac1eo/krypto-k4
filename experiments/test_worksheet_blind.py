import unittest
from string import ascii_uppercase

from english_model import heldout_windows
from periods import DEFAULT_INPUT, read_cribs
from worksheet_blind import WIDTHS, candidates, encrypt


class BlindWorksheetTest(unittest.TestCase):
    def test_plant_and_reencrypt_all_alternatives(self):
        text = next(iter(heldout_windows().values()))
        positions = [p for p, _ in read_cribs(DEFAULT_INPUT)[1]]
        cribs = [(p, text[p - 1]) for p in positions]
        for widths, first, gap in ((WIDTHS[0], False, len(text)), (WIDTHS[1], True, 36)):
            key = tuple(ascii_uppercase.index(c) for c in 'UNRELATED')
            cipher = encrypt(text, widths, first, key, gap)
            readings = candidates(cipher, cribs)
            self.assertIn((widths, first, key, gap), readings[text])
            for reading, choices in readings.items():
                self.assertTrue(all(reading[p - 1] == letter for p, letter in cribs))
                for route, route_first, recovered_key, omitted in choices:
                    self.assertEqual(encrypt(reading, route, route_first, recovered_key, omitted), cipher)
