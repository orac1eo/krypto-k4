"""Test a cell deleted after transposition of a complete Kryptos worksheet."""

import argparse
from collections import Counter
from math import gcd
from random import Random

from english_model import heldout_windows, trigram_table
from gromark_search import _scored_starts
from language_controls import overlay, score
from material_clue import CONVENTIONS
from modular_routes import equalities, modular_route
from periods import ALPHABETS, DEFAULT_INPUT, read_cribs


def layouts(n):
    """Return plaintext-to-ciphertext routes on n+1 cells, with the omitted pair linked."""
    full = n + 1
    for step in range(1, full + 1):
        if gcd(step, full + 1) != 1:
            continue
        destination = modular_route(full, step)
        for hole, lost in enumerate(destination):
            yield step, hole, lost, destination


def observations(ciphertext, cribs, hole, lost, destination):
    rows = []
    for pos, plain in cribs:
        i = pos - 1 + (pos - 1 >= hole)
        j = destination[i]
        rows.append((i, j, plain, ciphertext[j - (j > lost)]))
    return rows


def reconstruct(ciphertext, cribs, period, setting):
    """Recover a crib-determined key and reading, and re-encrypt every retained cell."""
    step, hole, lost, order, conv = setting
    dest = modular_route(len(ciphertext) + 1, step)
    pa, ca, sign = CONVENTIONS[conv]
    key = [None] * period
    if dest[hole] != lost:
        raise ValueError('The omitted input must travel to the omitted output')
    for i, j, plain, cipher in observations(ciphertext, cribs, hole, lost, dest):
        phase = (j if order else i) % period
        value = (ca.index(cipher) + sign * pa.index(plain)) % 26
        if key[phase] not in (None, value):
            raise ValueError('Inconsistent crib shifts')
        key[phase] = value
    if None in key:
        raise ValueError('An unobserved key phase prevents full recovery')
    reading = []
    for i, j in enumerate(dest):
        if i != hole:
            shift = key[(j if order else i) % period]
            cipher = ciphertext[j - (j > lost)]
            reading.append(pa[sign * (shift - ca.index(cipher)) % 26])

    # The missing plaintext symbol can be any letter. Follow the modular
    # permutation backwards on encryption and drop its one missing output.
    full = reading[:hole] + ['A'] + reading[hole:]
    inverse = pow(step, -1, len(full) + 1)
    output = []
    for j in range(len(full)):
        i = inverse * (j + 1) % (len(full) + 1) - 1
        shift = key[(j if order else i) % period]
        output.append(ca[(shift - sign * pa.index(full[i])) % 26])
    del output[lost]
    if ''.join(output) != ciphertext:
        raise AssertionError('Failed to re-encrypt the retained worksheet')
    return tuple(key), ''.join(reading)


def search(ciphertext, cribs, limit):
    counts = Counter()
    strongest = Counter()
    shortest = []
    minimum = limit + 1
    index = {a: {c: i for i, c in enumerate(a)} for a in ALPHABETS.values()}
    for step, hole, lost, destination in layouts(len(ciphertext)):
        rows = observations(ciphertext, cribs, hole, lost, destination)
        shifts = [tuple((index[q][c] + sign * index[p][a]) % 26 for _, _, a, c in rows)
                  for p, q, sign in CONVENTIONS]
        for order in (0, 1):
            coords = [r[order] for r in rows]
            for period in range(1, limit + 1):
                edges = equalities(coords, period)
                for conv, values in enumerate(shifts):
                    if all(values[i] == values[j] for i, j in edges):
                        counts[period] += 1
                        strongest[period] = max(strongest[period], len(edges))
                        if period < minimum:
                            minimum = period
                            shortest = []
                        if period == minimum:
                            shortest.append((step, hole, lost, order, conv))
    return counts, strongest, shortest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--limit', type=int, default=26)
    parser.add_argument('--shuffles', type=int, default=0)
    args = parser.parse_args()
    text, cribs = read_cribs(DEFAULT_INPUT)
    if not 1 <= args.limit <= len(text) + 1 or args.shuffles < 0:
        parser.error('period limit outside the worksheet or negative shuffle count')
    counts, checks, shortest = search(text, cribs, args.limit)
    starts = _scored_starts(len(text), {i - 1 for i, _ in cribs})
    weights = trigram_table()
    print('Period, fitting settings, maximum repeated-phase comparisons')
    for p in sorted(counts):
        print(p, counts[p], checks[p])
    for setting in shortest:
        step, hole, lost, order, conv = setting
        p = min(counts)
        used = {r[order] % p for r in observations(text, cribs, hole, lost,
                                                   modular_route(len(text) + 1, step))}
        print('Multiplier, missing input and output (1-based), order, convention, known phases:',
              step, hole + 1, lost + 1, ('shift-first', 'route-first')[order], conv, len(used))
        if len(used) == p:
            key, reading = reconstruct(text, cribs, p, setting)
            print('Key ranks:', *key)
            print('Verified retained reading:', reading)
            print('Hidden-site trigram score:', score(reading, starts, weights) / 1000)
    scores = [score(overlay(p, cribs), starts, weights) / 1000 for p in heldout_windows().values()]
    print('Held-out English score range with cribs inserted:', min(scores), max(scores))
    rng = Random(11098)
    for i in range(args.shuffles):
        c, _, _ = search(''.join(rng.sample(text, len(text))), cribs, args.limit)
        print('Shuffle', i + 1, 'first fit', min(c, default=None))


if __name__ == '__main__':
    main()
