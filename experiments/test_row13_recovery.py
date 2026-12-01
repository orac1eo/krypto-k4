import unittest
from periods import DEFAULT_INPUT, read_cribs
from row13_recovery import canonical_triple, control_pairs, geometries, slot_sequence


class RowRecoveryTests(unittest.TestCase):
    def test_local_unseen_label_pattern(self):
        known = {0, 1}
        self.assertEqual(canonical_triple((27, 28, 27), known), (26, 27, 26))
        self.assertEqual(canonical_triple((28, 1, 28), known), (26, 1, 26))

    def test_planted_shape_and_all_cribs_in_enumeration(self):
        text, cribs = read_cribs(DEFAULT_INPUT)
        cases = iter(control_pairs(cribs, text))
        for adjacent in (False, True):
            _, _, truth, cipher = next(cases)
            next(cases)  # Paired shuffle.
            matches = 0
            seen = set()
            for shifts in geometries(cipher, cribs, adjacent):
                self.assertNotIn(shifts, seen)
                seen.add(shifts)
                slots = slot_sequence(cipher, shifts, adjacent)
                pairs = {(slots[i - 1], p) for i, p in cribs}
                self.assertEqual(len(pairs), len({i for i, _ in pairs}))
                self.assertEqual(len(pairs), len({p for _, p in pairs}))
                matches += len(set(zip(slots, truth))) == len(set(slots)) == len(set(truth))
            self.assertGreater(matches, 0)
