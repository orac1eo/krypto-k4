"""Shuffle K4 while retaining the physical routes, hole placements and key conventions."""

import argparse
from collections import Counter
from functools import lru_cache
from random import Random

from material_clue import CONVENTIONS
from missing_route_cell import layouts
from modular_routes import equalities
from periods import ALPHABETS, DEFAULT_INPUT, read_cribs


def constraint_sets(length, cribs, period):
    """Group labelled settings imposing identical differences on the ciphertext."""
    settings = Counter()
    for _, hole, lost, destinations in layouts(length):
        inputs = [pos - 1 + (pos - 1 >= hole) for pos, _ in cribs]
        outputs = [destinations[i] for i in inputs]
        letters = [j - (j > lost) for j in outputs]
        for clock in (inputs, outputs):
            edges = equalities(clock, period)
            for plain, cipher, sign in CONVENTIONS:
                tests = []
                for a, b in edges:
                    i, j = letters[a], letters[b]
                    delta = sign * (plain.index(cribs[b][1]) - plain.index(cribs[a][1]))
                    if i > j:
                        i, j, delta = j, i, -delta
                    tests.append((cipher, i, j, delta % 26))
                settings[tuple(sorted(tests))] += 1
    return settings


def fit_counts(texts, settings):
    """Evaluate the equality tests over all controls in parallel with integer bitsets."""
    width = len(texts[0])
    masks = [[0] * 26 for _ in range(width)]
    for k, text in enumerate(texts):
        bit = 1 << k
        for pos, letter in enumerate(text):
            masks[pos][ord(letter) - 65] |= bit
    rows = {alphabet: [[row[ord(c) - 65] for c in alphabet] for row in masks]
            for alphabet in ALPHABETS.values()}

    @lru_cache(maxsize=None)
    def matching(alphabet, i, j, delta):
        left, right = rows[alphabet][i], rows[alphabet][j]
        return sum(left[(v + delta) % 26] & right[v] for v in range(26))

    counts = [0] * len(texts)
    for tests, weight in settings.items():
        survivors = (1 << len(texts)) - 1
        for test in tests:
            survivors &= matching(*test)
            if not survivors:
                break
        while survivors:
            bit = survivors & -survivors
            counts[bit.bit_length() - 1] += weight
            survivors -= bit
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--shuffles', type=int, default=999)
    parser.add_argument('--period', type=int, default=22)
    parser.add_argument('--earliest', action='store_true', help='also search all shorter periods on the same controls')
    args = parser.parse_args()
    text, cribs = read_cribs(DEFAULT_INPUT)
    if args.shuffles < 1 or not 1 <= args.period <= len(text) + 1:
        parser.error('expected at least one shuffle and a period in the worksheet range')
    rng = Random(11022)
    controls = [''.join(rng.sample(text, len(text))) for _ in range(args.shuffles)]
    texts = [text] + controls
    earliest = [None] * len(texts)
    for period in range(1 if args.earliest else args.period, args.period + 1):
        settings = constraint_sets(len(text), cribs, period)
        counts = fit_counts(texts, settings)
        for k, count in enumerate(counts):
            if count and earliest[k] is None:
                earliest[k] = period
    observed, *null = counts
    print('Period, labelled settings, distinct constraint sets:', args.period, sum(settings.values()), len(settings))
    print('Observed fits:', observed)
    print('Shuffled fits:', sorted(Counter(null).items()))
    print('At least as many fits as observed:', sum(x >= observed for x in null), 'of', len(null))
    if args.earliest:
        print('First observed fitting period:', earliest[0])
        print('First shuffled fitting period:', dict(Counter(earliest[1:])))
        print('Any fit by period', args.period, ':', sum(p is not None for p in earliest[1:]), 'of', len(null))


if __name__ == '__main__':
    main()
