import unittest

from missing_route_cell import reconstruct, search
from periods import DEFAULT_INPUT, read_cribs


class MissingRouteCellTests(unittest.TestCase):
    def test_two_complete_keys_and_off_crib_agreement(self):
        c, cribs = read_cribs(DEFAULT_INPUT)
        plain = []
        for setting, beginning in (((74, 22, 18, 1, 6), 'ZERAWWDWQJ'),
                                   ((74, 32, 65, 1, 1), 'QQXGUSXIZV')):
            key, text = reconstruct(c, cribs, 22, setting)
            self.assertEqual(len(key), 22)
            self.assertTrue(text.startswith(beginning))
            self.assertTrue(all(text[i - 1] == p for i, p in cribs))
            plain.append(text)
        same = [(i, a) for i, (a, b) in enumerate(zip(*plain), 1)
                if a == b and i not in dict(cribs)]
        self.assertEqual(same, [(17, 'Y'), (51, 'P'), (58, 'Q')])

    def test_small_literal_deleted_output(self):
        # Five input letters on residues 1..5 modulo 6. Multiplication by 5
        # reverses them. Encrypt on the destination clock with shifts 4 and 9.
        full = 'QBMJT'
        cipher = ''.join(chr(65 + (ord(c) - 65 + (4, 9)[i % 2]) % 26)
                         for i, c in enumerate(reversed(full)))
        retained = cipher[:3] + cipher[4:]
        cribs = list(enumerate('QMJT', 1))
        counts, _, shortest = search(retained, cribs, 2)
        self.assertEqual(min(counts), 2)
        self.assertIn((5, 1, 3, 1, 0), shortest)
        self.assertEqual(reconstruct(retained, cribs, 2, (5, 1, 3, 1, 0)),
                         ((4, 9), 'QMJT'))
