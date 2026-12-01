import unittest
from itertools import permutations, product
from random import Random
from string import ascii_uppercase

from column_running_key import KeyOffsets, pk5_control, search


class ColumnKeyTests(unittest.TestCase):
    def test_offsets_and_complete_routes_against_enumeration(self):
        rng = Random(60602)
        for trial, (after, (p, k)) in enumerate(product((False, True), ((1, 1), (-1, 1), (1, -1)))):
            width = 3
            source = "REDWOOD"
            plain = "".join(rng.choices(ascii_uppercase, k=13))
            keys = list(product(permutations(range(width)), product((False, True), repeat=width)))

            def encrypt(model, offset):
                order, directions = model
                out = []
                for col, up in zip(order, directions):
                    cells = list(range(col, len(plain), width))
                    for pos in (reversed(cells) if up else cells):
                        index = (len(out) if after else pos) + offset
                        shift = ascii_uppercase.index(source[index % len(source)])
                        out.append(ascii_uppercase[(p * ascii_uppercase.index(plain[pos]) + k * shift) % 26])
                return "".join(out)

            target = encrypt(rng.choice(keys), trial)
            positions = (1, 5, 12)  # Partial plaintext and a ragged last row.
            cribs = [(pos, plain[pos - 1]) for pos in positions]
            offsets, routes = search(target, cribs, width, ascii_uppercase,
                                     KeyOffsets(source, ascii_uppercase, len(plain)),
                                     after=after, plain_sign=p, key_sign=k)
            for offset in range(len(source)):
                allowed = set()
                for model in keys:
                    order, directions = model
                    known_only = []
                    for col, up in zip(order, directions):
                        cells = list(range(col, len(plain), width))
                        known_only.extend(pos + 1 in positions for pos in (reversed(cells) if up else cells))
                    proposed = encrypt(model, offset)
                    if all(a == b for a, b, known in zip(target, proposed, known_only) if known):
                        allowed.add(tuple(zip(*model)))
                self.assertEqual(allowed, set(routes(offset)))
                self.assertEqual(bool(allowed), bool(offsets & (1 << offset)))

    def test_pk5_recovery(self):
        self.assertEqual(pk5_control(), (1, 1, True))
