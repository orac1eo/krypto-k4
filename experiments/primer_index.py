"""Index all 100,000 decimal Gromark streams by equal digits at two positions."""

from collections import defaultdict
from functools import lru_cache
from itertools import combinations


PRIMERS = 100_000
ALL = (1 << PRIMERS) - 1


def primer_digits(number):
    return tuple(map(int, f"{number:05d}"))


def numbers(mask):
    """Yield the primer numbers whose bits are set, in numerical order."""
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def _decimal_columns():
    # At the tens place, e.g., digit 3 occupies ten consecutive bits in
    # each block of 100 primers. Multiplication repeats that run of ones.
    for width in (10_000, 1_000, 100, 10, 1):
        blocks = ALL // ((1 << (10 * width)) - 1)
        first = blocks * ((1 << width) - 1)
        yield tuple(first << (digit * width) for digit in range(10))


class PrimerIndex:
    def __init__(self, length):
        if length < 0:
            raise ValueError("Stream length must be nonnegative")
        columns = list(_decimal_columns())
        for i in range(5, length):
            col = [0] * 10
            for a, left in enumerate(columns[i - 5]):
                for b, right in enumerate(columns[i - 4]):
                    col[(a + b) % 10] |= left & right
            columns.append(col)
        # Four binary planes suffice to compare two decimal digits.
        self.planes = [tuple(sum(mask for d, mask in enumerate(col) if d & (1 << bit))
                             for bit in range(4)) for col in columns[:length]]
        self.equal_digits = lru_cache(maxsize=512)(self._equal_digits)

    def _equal_digits(self, i, j):
        different = 0
        for a, b in zip(self.planes[i], self.planes[j]):
            different |= a ^ b
        return ALL ^ different

    def prefilter(self, plain, cipher, positions=None):
        """Necessary same-digit tests before exact two-alphabet completion.

        plain and cipher give aligned observations in the same order.
        positions gives their zero-based indices in the full digit stream.
        """
        if positions is None:
            positions = range(len(plain))
        if len(plain) != len(cipher) or len(plain) != len(positions):
            raise ValueError("Plaintext, ciphertext and positions must have equal lengths")
        if any(i < 0 or i >= len(self.planes) for i in positions):
            raise ValueError("An observation falls outside the indexed stream")
        pairs = defaultdict(list)
        by_plain = defaultdict(list)
        by_cipher = defaultdict(list)
        for i, p, c in zip(positions, plain, cipher):
            pairs[p, c].append(i)
            by_plain[p].append((i, c))
            by_cipher[c].append((i, p))
        mask = ALL
        for group in pairs.values():
            for i in group[1:]:
                mask &= self.equal_digits(group[0], i)
                if not mask:
                    return 0
        for groups in (by_plain, by_cipher):
            for entries in groups.values():
                for (i, x), (j, y) in combinations(entries, 2):
                    if x != y:
                        mask &= ~self.equal_digits(i, j)
                        if not mask:
                            return 0
        return mask
