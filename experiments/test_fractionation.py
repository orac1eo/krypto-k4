import unittest
from itertools import product
from random import Random

from fractionation import (SYMBOLS, alphabetic_witness, coordinate_classes,
                          implied_letters, solve, transform)
from periods import DEFAULT_INPUT, read_cribs


class FractionationTests(unittest.TestCase):
    def test_component_search_against_all_digit_assignments(self):
        rng = Random(718)
        for _ in range(40):
            sides = [{ch: tuple(rng.randrange(5) for _ in range(3))
                      for ch in "ABCDEFG"} for _ in range(2)]
            exhaustive = any(
                all(len({tuple(values[i] for i in roots) for roots in side.values()})
                    == len(side) for side in sides)
                for values in product(range(3), repeat=5)
            )
            self.assertEqual(solve(sides) is not None, exhaustive)

    def test_aca_example(self):
        cube = "EXTRAODINYBCFGHJKLMPQSUVWZ#"
        plain = "TRIFIDSAREFRACTIONATEDCIPHERS"
        cipher = "EYMXVUCRYYYYEAYVYOVVXITDPATHE"
        self.assertEqual(transform(plain, cube, cube, 10), cipher)
        self.assertEqual(transform(cipher, cube, cube, 10, reverse=True), plain)
        full = list(enumerate(plain, 1))
        self.assertIsNotNone(solve(coordinate_classes(cipher, full, 10, shared=True)))

    def test_independent_cubes_both_directions(self):
        rng = Random(316)
        for reverse in (False, True):
            p, c = ("".join(rng.sample(SYMBOLS, 27)) for _ in range(2))
            plain = "".join(rng.choices(SYMBOLS, k=97))
            cipher = transform(plain, p, c, 7, reverse)
            self.assertEqual(transform(cipher, c, p, 7, not reverse), plain)
            self.assertIsNotNone(solve(coordinate_classes(cipher, list(enumerate(plain, 1)),
                                                          7, reverse=reverse)))

    def test_conditional_predictions_for_period_23(self):
        text, cribs = read_cribs(DEFAULT_INPUT)
        self.assertEqual(implied_letters(text, cribs, 23), {1: "E", 2: "A", 39: "S"})
        self.assertIsNone(solve(coordinate_classes(text, cribs + [(3, "S")], 23)))
        p, c, reading = alphabetic_witness(text, cribs, 23)
        self.assertTrue(reading.startswith("EA"))
        self.assertNotIn("#", reading)
        self.assertEqual(transform(reading, p, c, 23), text)


if __name__ == "__main__":
    unittest.main()
