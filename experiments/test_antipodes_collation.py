import unittest

from antipodes_collation import collate


class AntipodesCollationTests(unittest.TestCase):
    def test_partial_overlap_leaves_unobserved_letters_unknown(self):
        result = collate('ABCDEFGHIJ', [
            {'id': 'a', 'copy': 'upper', 'transcribed_letters': 'BCD'},
            {'id': 'b', 'copy': 'upper', 'transcribed_letters': 'DEF'}])
        self.assertEqual(result['copies']['upper']['observed_mask'], '?BCDEF????')
        self.assertEqual(result['copies']['upper']['observed_letters'], 5)
        self.assertEqual(result['copies']['lower']['observed_mask'], '?' * 10)

    def test_ambiguous_and_unmatched_readings_are_not_completed(self):
        result = collate('ABCABC', [
            {'id': 'ambiguous', 'copy': 'upper', 'transcribed_letters': 'ABC'},
            {'id': 'unmatched', 'copy': 'lower', 'transcribed_letters': 'ABX'}])
        self.assertEqual(result['unresolved_observations'], ['ambiguous', 'unmatched'])
        self.assertEqual(result['copies']['upper']['observed_letters'], 0)
        self.assertEqual(result['copies']['lower']['observed_letters'], 0)
