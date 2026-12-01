import json
import unittest
from itertools import product

from morse_pulses import signal
from morse_timing import additive_fit, feedback_settings, permutation_fit, phase_ages, placements, scan
from periods import ALPHABETS, DEFAULT_INPUT, read_cribs
from word_feedback import observations


def direct_tables(rows, b, c, spacing, parity=None):
    """Try starts sequentially, installing the two bijections as the search goes."""
    images, preimages = {}, {}

    def visit(index, previous_start):
        if index == len(rows):
            return True
        pos, p, v, prior, previous = rows[index]
        for starts in (False, True):
            if starts and (pos - previous_start < spacing or (parity is not None and pos % 2 != parity)):
                continue
            value = v if starts else (v - b * prior - c * previous) % 26
            if images.get((starts, p), value) != value or preimages.get((starts, value), p) != p:
                continue
            fresh = (starts, p) not in images
            images[starts, p] = value
            preimages[starts, value] = p
            if visit(index + 1, pos if starts else previous_start):
                return True
            if fresh:
                del images[starts, p]
                del preimages[starts, value]
        return False

    return visit(0, -1000)


class MorseTimingTests(unittest.TestCase):
    def test_age_boundaries_on_both_faces(self):
        tape = signal([".-", ".", "-"])
        self.assertEqual(tape, "._---___.___---")
        for oriented, onsets in ((tape, [0, 8, 12]), (tape[::-1], [0, 6, 10])):
            self.assertEqual([i for i, age in enumerate(phase_ages(oriented)) if age == 0], onsets)
        self.assertEqual(len(list(placements([("short", [".-"])], 1, 7))), 0)

    def test_frozen_inverse_tables_and_heldout_collisions(self):
        phases = [1, 2, 1, 2, 1]
        training, target = [(1, "A"), (2, "B")], [(3, "A"), (4, "C"), (5, "D")]
        self.assertEqual(permutation_fit(phases, "XYXZW", training, target), ({3: "A"}, True))
        self.assertEqual(permutation_fit(phases, "XYXZX", training, target), ({3: "A", 5: "A"}, False))
        self.assertEqual(additive_fit(phases, [3, 4, 3, 4, 5], 2), (2, 3, False))

    def test_planted_timed_key_predicts_all_eleven_letters(self):
        text, cribs = read_cribs(DEFAULT_INPUT)
        sources = json.loads(DEFAULT_INPUT.with_name("morse.json").read_text())
        groups = next(row["groups"] for row in sources["fragments"] if row["id"] == "forces")
        ages = phase_ages(signal(groups))[18:18 + 53]
        plain = dict(cribs)
        cipher = list(text)
        for i, age in enumerate(ages, 22):
            letter = plain.get(i, "Z")
            cipher[i - 1] = chr(65 + (ord(letter) - 65 + 7 * age + 5) % 26)
        tally, _, _ = scan([("plant", groups)], "".join(cipher), cribs[:13], cribs[13:], 22, 74)
        self.assertGreaterEqual(tally["additive joint"], 1)
        self.assertEqual(tally["best correct"], 11)

    def test_spacing_exhaustion_against_direct_tables(self):
        text, cribs = read_cribs(DEFAULT_INPUT)
        for spacing, parity in ((3, None), (1, 1)):
            expected = set()
            for pname, cname in product(ALPHABETS, repeat=2):
                rows = observations(text, cribs, ALPHABETS[pname], ALPHABETS[cname], set())
                for b, c in product(range(26), repeat=2):
                    if direct_tables(rows, b, c, spacing, parity):
                        expected.add((pname, cname, b, c))
            actual = feedback_settings(text, cribs, spacing, parity)
            self.assertEqual(set(actual), expected)
            self.assertEqual(len(actual), 0 if spacing == 3 else 3)
