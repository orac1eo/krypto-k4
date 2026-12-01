"""Test K3-style multiplication of one-based positions modulo message length plus one."""

import argparse
from collections import Counter
from itertools import product
from math import gcd
from random import Random

from periods import ALPHABETS, DEFAULT_INPUT, read_cribs
from route_transfer import shift_observations


def modular_route(length, multiplier):
    """Return the plaintext index read at each ciphertext index, both zero-based."""
    modulus = length + 1
    if gcd(multiplier, modulus) != 1:
        raise ValueError("Multiplier must be coprime to length plus one")
    return [multiplier * j % modulus - 1 for j in range(1, modulus)]


def equalities(positions, period):
    """Compare each phase with its first observation. The edges form a forest."""
    seen = {}
    pairs = []
    for i, pos in enumerate(positions):
        reference = seen.setdefault(pos % period, i)
        if reference != i:
            pairs.append((reference, i))
    return pairs


def prepare(ciphertext, cribs):
    plans = []
    for multiplier in range(1, len(ciphertext) + 1):
        if gcd(multiplier, len(ciphertext) + 1) != 1:
            continue
        route = modular_route(len(ciphertext), multiplier)
        for order in ("shift-first", "route-first"):
            sample = shift_observations(
                ciphertext, cribs, route, order, ALPHABETS["A-Z"], ALPHABETS["A-Z"], -1
            )
            positions = [i for i, _ in sample]
            tests = [(p, equalities(positions, p)) for p in range(1, len(ciphertext) + 1)]
            plans.append((multiplier, route, order, tests))
    return plans


def scan(ciphertext, cribs, plans):
    counts = Counter()
    best = 0
    first_tested_fit = None
    strongest = []
    for multiplier, route, order, tests in plans:
        for plain, cipher, sign in product(ALPHABETS, ALPHABETS, (-1, 1)):
            observations = shift_observations(
                ciphertext, cribs, route, order, ALPHABETS[plain], ALPHABETS[cipher], sign
            )
            shifts = [k for _, k in observations]
            for period, pairs in tests:
                if not pairs:
                    counts["no comparison"] += 1
                elif any(shifts[i] != shifts[j] for i, j in pairs):
                    counts["conflict"] += 1
                else:
                    counts["fit with comparisons"] += 1
                    if first_tested_fit is None or period < first_tested_fit:
                        first_tested_fit = period
                    if len(pairs) > best:
                        best = len(pairs)
                        strongest.clear()
                    if len(pairs) == best:
                        strongest.append((multiplier, order, plain, cipher, sign, period))
    return counts, first_tested_fit, best, strongest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shuffles", type=int, default=0)
    args = parser.parse_args()
    if args.shuffles < 0:
        parser.error("shuffle count must be nonnegative")
    text, cribs = read_cribs(DEFAULT_INPUT)
    plans = prepare(text, cribs)
    counts, first, best, strongest = scan(text, cribs, plans)
    for label, count in sorted(counts.items()):
        print(f"{label}: {count}")
    print("Smallest period passing a comparison:", first)
    print("Maximum satisfied equalities in a consistent fit:", best)
    for case in strongest:
        print(" ", *case)
    if args.shuffles:
        rng = Random(20261202)
        histogram = Counter()
        for _ in range(args.shuffles):
            letters = list(text)
            rng.shuffle(letters)
            score = scan("".join(letters), cribs, plans)[2]
            histogram[score] += 1
        print("Shuffled maxima (equalities: texts):", dict(sorted(histogram.items())))
        print("At or above K4:", sum(n for k, n in histogram.items() if k >= best))


if __name__ == "__main__":
    main()
