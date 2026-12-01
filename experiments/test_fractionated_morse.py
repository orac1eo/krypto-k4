import unittest
from itertools import product
from random import Random
from string import ascii_uppercase

from fractionated_morse import (
    DEFAULT_INPUT, TRIPLETS, complete_key, encode_fragment, joint_key, read_cribs, route_counts, scan_fragment,
)


def encrypt(tape, alphabet):
    tape += "x" * (-len(tape) % 3)
    return "".join(alphabet[TRIPLETS.index(tape[i:i + 3])] for i in range(0, len(tape), 3))


class FractionatedMorseTests(unittest.TestCase):
    def test_aca_example_and_unaligned_fragments(self):
        tape = encode_fragment("COMEATONCE", (1 << 3) | (1 << 5))
        alphabet = "".join(dict.fromkeys("ROUNDTABLE" + ascii_uppercase))
        ciphertext = encrypt(tape, alphabet)
        self.assertEqual(ciphertext, "CBIILTMHVVFL")
        fragments = [
            ("OM", 5, 0),   # first mark in the third trit of a group
            ("EAT", 12, 1), # word break after E, first mark on a group boundary
            ("NC", 25, 0),  # first mark in the second trit of a group
        ]
        hits = []
        for letters, offset, breaks in fragments:
            placements = scan_fragment(ciphertext, letters).placements
            matched = [p for p in placements if (p.start, p.word_breaks) == (offset, breaks)]
            self.assertEqual(len(matched), 1)
            hits.append(matched[0])
        self.assertTrue(joint_key(hits[0], hits[2]))

    def test_planted_k4_spans_with_97_ciphertext_letters(self):
        rng = Random(1990)
        plain = [rng.choice("ET") for _ in range(97)]
        plain[21:34] = "EASTNORTHEAST"
        plain[63:74] = "BERLINCLOCK"
        # Choose the word divisions EAST NORTH EAST and BERLIN CLOCK.
        boundaries = (1 << 24) | (1 << 29) | (1 << 68)
        available = [i for i in range(97) if not 21 <= i < 34 and not 63 <= i < 74]
        extra = 291 - len(encode_fragment(plain, boundaries))
        for i in rng.sample(available, extra):
            plain[i] = rng.choice("AINM")  # one extra trit
        alphabet = "".join(rng.sample(ascii_uppercase, 26))
        ciphertext = encrypt(encode_fragment(plain, boundaries), alphabet)
        self.assertEqual(len(ciphertext), 97)
        hits = []
        for start, stop in ((21, 34), (63, 74)):
            offset = len(encode_fragment(plain[:start], boundaries)) + 1
            pattern = (boundaries >> start) & ((1 << (stop - start - 1)) - 1)
            actual = scan_fragment(ciphertext, plain[start:stop]).placements
            match, = [p for p in actual if (p.start, p.word_breaks) == (offset, pattern)]
            hits.append(match)
        self.assertTrue(joint_key(*hits))

        transposed = list(ciphertext)
        for i, letter in enumerate(ciphertext):
            transposed[(39 + 13 * i) % 97] = letter
        routed = route_counts("".join(transposed), 13, "EASTNORTHEAST", "BERLINCLOCK", 21, 29)
        self.assertGreater(routed["shared_key"], 0)

    def test_circular_counts_against_every_linear_start(self):
        tape = encode_fragment("COMEATONCE", (1 << 3) | (1 << 5))
        ciphertext = encrypt(tape, ascii_uppercase)
        length = len(ciphertext)
        stride = 5
        route = "".join(ciphertext[i * stride % length] for i in range(length))
        ordered = positioned = shared = 0
        for cut in range(length):
            linear = route[cut:] + route[:cut]
            left = scan_fragment(linear, "OM").placements
            right = scan_fragment(linear, "NC").placements
            for a, b in product(left, right):
                if a.stop >= b.start:
                    continue
                ordered += 1
                if a.start >= 2 and b.start - a.stop >= 9:
                    positioned += 1
                    shared += joint_key(a, b)
        counts = route_counts(ciphertext, stride, "OM", "NC", 1, 4)
        self.assertEqual((counts["ordered"], counts["positioned"], counts["shared_key"]),
                         (ordered, positioned, shared))

    def test_seen_letters_need_a_matching(self):
        self.assertFalse(complete_key({"A": 3, "B": 3, "C": 3}))
        self.assertTrue(complete_key({"A": 3, "B": 1, "C": 6}))

    def test_k4_berlin_by_literal_whole_group_scan(self):
        # An independent check of the strongest exclusion. Ignore partial groups.
        ciphertext, _ = read_cribs(DEFAULT_INPUT)
        morse = ("-...", ".", ".-.", ".-..", "..", "-.", "-.-.", ".-..", "---", "-.-.", "-.-")
        tested = 0
        for gaps in product(("x", "xx"), repeat=len(morse) - 1):
            tape = morse[0] + "".join(gap + letter for gap, letter in zip(gaps, morse[1:]))
            for start in range(3 * len(ciphertext) - len(tape) + 1):
                tested += 1
                first = (start + 2) // 3
                last = (start + len(tape)) // 3
                triplets = [tape[3 * i - start:3 * i - start + 3] for i in range(first, last)]
                letters = ciphertext[first:last]
                # A finite relation is bijective on its support exactly when the
                # number of distinct pairs equals both marginal cardinalities.
                if len(set(letters)) == len(set(triplets)) == len(set(zip(letters, triplets))):
                    self.fail(f"Found a whole-group fit at {start} with gaps {gaps}")
        self.assertEqual(tested, 248832)

    def test_two_k4_cribs_fail_separately(self):
        ciphertext, _ = read_cribs(DEFAULT_INPUT)
        for text, flank, expected in (("EASTNORTHEAST", False, (20, 8)),
                                     ("EASTNORTHEAST", True, (11, 0)),
                                     ("BERLINCLOCK", False, (0, 0))):
            result = scan_fragment(ciphertext, text, flank)
            self.assertEqual((result.whole_groups, len(result.placements)), expected)
