"""Calibrate the number of crib-compatible Gromark primers on shuffled K4."""

from fractions import Fraction
from functools import lru_cache
from math import perm
from random import Random

from gromark import can_pack, chain, mixed_components
from periods import DEFAULT_INPUT, read_cribs
from primer_index import PRIMERS, PrimerIndex, numbers, primer_digits


TRIALS = 199
THRESHOLD = 39


def rank_assignment_count(components, size=26):
    """Count assignments to the ranks of observed labels on both sides."""
    if components is None:
        return 0
    if not components:
        return 1
    rotations = []
    for pair in sorted(components, key=lambda t: sum(map(len, t)), reverse=True):
        rotations.append([
            tuple(sum(1 << ((rank + offset) % size) for rank in side) for side in pair)
            for offset in range(size)
        ])

    def place(i, used_p, used_c):
        if i == len(rotations):
            return 1
        return sum(place(i + 1, used_p | p, used_c | c) for p, c in rotations[i]
                   if not (p & used_p or c & used_c))

    # A common translation acts freely on assignments with at least one label.
    return size * place(1, *rotations[0][0])


class PrimerCounter:
    def __init__(self, length, cribs):
        self.index = PrimerIndex(length)
        self.positions = [i - 1 for i, _ in cribs]
        self.plain = "".join(p for _, p in cribs)
        last = max(self.positions) + 1

        @lru_cache(maxsize=100_000)
        def digits_at_cribs(primer):
            digits = chain(primer_digits(primer), last)
            return bytes(digits[i] for i in self.positions)

        self.digits = digits_at_cribs

    def components(self, cipher):
        mask = self.index.prefilter(self.plain, cipher, self.positions)
        for primer in numbers(mask):
            pieces = mixed_components(zip(self.plain, cipher, self.digits(primer)))
            if pieces is not None:
                yield primer, pieces

    def count(self, cipher, stop=None):
        count = 0
        for _, pieces in self.components(cipher):
            if can_pack(pieces):
                count += 1
                if count == stop:
                    break
        return count


def shuffle_counts(counter, letters, positions, seed):
    """Each draw permutes a fresh copy, preserving the supplied inventory."""
    rng = Random(seed)
    zeros = 0
    at_threshold = 0
    for _ in range(TRIALS):
        shuffled = list(letters)
        rng.shuffle(shuffled)
        observed = "".join(shuffled[i] for i in positions)
        n = counter.count(observed, stop=THRESHOLD)
        zeros += n == 0
        at_threshold += n == THRESHOLD
    return zeros, TRIALS - zeros - at_threshold, at_threshold


def main():
    text, cribs = read_cribs(DEFAULT_INPUT)
    counter = PrimerCounter(len(text), cribs)
    obs = "".join(text[i] for i in counter.positions)
    counts = [rank_assignment_count(pieces) for _, pieces in counter.components(obs)]
    positive = [n for n in counts if n]
    p, c = len(set(counter.plain)), len(set(obs))
    probability = Fraction(sum(positive), PRIMERS * perm(26, p) * perm(26, c))
    iid = Fraction(1, 26**len(obs))
    print("K4 exact primer count:", len(positive))
    print("Observed rank assignments per feasible primer (min, max):", min(positive), max(positive))
    print("Total observed rank assignments:", sum(positive))
    print("Crib likelihood under a uniform primer and alphabets:", probability)
    print("Crib likelihood under iid uniform ciphertext:", iid)
    print("Likelihood ratio:", float(probability / iid), flush=True)
    print("Shuffle outcomes (0, 1..38, 39+)")
    print("Full ciphertext:", shuffle_counts(counter, text, counter.positions, 394199), flush=True)
    print("Crib-site ciphertext:", shuffle_counts(counter, obs, range(len(obs)), 394200))


if __name__ == "__main__":
    main()
