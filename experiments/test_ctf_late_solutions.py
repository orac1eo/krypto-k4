import json
import unittest

from ctf_late_solutions import FIXTURE, spiral_route, transform


class LateCTFSolutionsTests(unittest.TestCase):
    def test_published_constructions_match_official_ciphertexts(self):
        records = json.loads(FIXTURE.read_text())['records']
        self.assertEqual([(row['puzzle'], len(row['ciphertext'])) for row in records],
                         [('PK8', 153), ('PK9', 144), ('PK10', 504)])
        for row in records:
            self.assertEqual(transform(row['plaintext'], row['layers']), row['ciphertext'])
            self.assertEqual(transform(row['ciphertext'], row['layers'], inverse=True), row['plaintext'])

    def test_spiral_edges_and_direction(self):
        self.assertEqual(spiral_route(6, 3), [2, 5, 4, 3, 0, 1])
        self.assertEqual(spiral_route(5, 1), [0, 1, 2, 3, 4])
        self.assertEqual(spiral_route(5, 5), [4, 3, 2, 1, 0])
        for height in range(1, 6):
            for width in range(1, 6):
                self.assertEqual(sorted(spiral_route(height * width, width)), list(range(height * width)))
        with self.assertRaises(ValueError):
            spiral_route(97, 12)
