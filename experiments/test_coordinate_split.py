"""Literal route, capacity, and small-alphabet checks."""

from copy import deepcopy
from itertools import permutations
import json
import unittest

from coordinate_split import (DATA, capacity_certificate, controls, decode, digest,
                              encode, frozen_routes, run, verify_certificate)
from periods import DEFAULT_INPUT, read_cribs


class CoordinateSplitTests(unittest.TestCase):
    def test_saved_certificates_and_literal_worksheet_routes(self):
        saved = json.loads((DATA/'coordinate-split.json').read_text())
        self.assertEqual(saved, json.loads(json.dumps(run())))
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        def turn(sequence, width):
            rows = [sequence[i:i+width] for i in range(0, len(sequence), width)]
            return [row[column] for column in range(width) for row in reversed(rows)
                    if column < len(row)]
        for first, second in ((42, 14), (14, 42)):
            expected = turn(turn(list(range(97)), first), second)
            self.assertEqual(dict(frozen_routes(97))[f'{first}-then-{second}'], expected)
        for row in saved['routes']:
            route = row['source_at_output']
            self.assertEqual(digest(route), row['mapping_sha256'])
            verify_certificate(row['certificate'], ciphertext, cribs, route)
            bad = deepcopy(row['certificate'])
            bad['observations'][0]['ciphertext_letter'] = '!'
            with self.assertRaises(AssertionError):
                verify_certificate(bad, ciphertext, cribs, route)

    def test_twenty_positive_controls(self):
        _, cribs = read_cribs(DEFAULT_INPUT)
        records = controls(frozen_routes(97), [i for i, _ in cribs])
        self.assertEqual(len(records), 20)
        self.assertEqual(len({(r['row_route'], r['column_route']) for r in records}), 20)
        self.assertTrue(all(len(r['recovered']) == 97 for r in records))

    def test_literal_two_by_three_alphabet_exhaustion(self):
        truth = 'ABACADBEF'
        row_route = list(reversed(range(9)))
        column_route = [(i+2)%9 for i in range(9)]
        plain, cipher = 'ABCDEF', 'FCADEB'
        positive = encode(truth, plain, cipher, row_route, column_route, columns=3)
        negative = ['A']*9
        for position, letter in zip((0, 2, 4), 'ABC'):
            negative[column_route.index(position)] = letter
        negative = ''.join(negative)
        cribs = list(enumerate(truth, 1))
        self.assertIsNone(capacity_certificate(positive, cribs, column_route))
        self.assertIsNotNone(capacity_certificate(negative, cribs, column_route))
        self.assertEqual(decode(positive, plain, cipher, row_route, column_route, 3), truth)
        # Every input and output rectangle: 720 squared complete keys.
        alphabets = list(permutations('ABCDEF'))
        hits = {positive: 0, negative: 0}
        for a in alphabets:
            ranks = {letter: rank for rank, letter in enumerate(a)}
            cells = [3*(ranks[truth[r]]//3)+ranks[truth[s]]%3
                     for r, s in zip(row_route, column_route)]
            for b in alphabets:
                text = ''.join(b[cell] for cell in cells)
                if text in hits:
                    hits[text] += 1
        self.assertGreater(hits[positive], 0)
        self.assertEqual(hits[negative], 0)


if __name__ == '__main__':
    unittest.main()
