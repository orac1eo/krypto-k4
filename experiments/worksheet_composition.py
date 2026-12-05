"""Fit a repeating additive key with one optional skipped phase and two K3 turns."""

import argparse
from collections import Counter, namedtuple
from functools import lru_cache
from itertools import product
from random import Random

from english_model import trigram_table
from language_controls import score

from material_clue import CONVENTIONS
from periods import DEFAULT_INPUT, read_cribs
from route_transfer import shift_observations, two_turn_route


Layout = namedtuple('Layout', 'route_name route order period hole')


@lru_cache(maxsize=None)
def routes(length):
    return {'identity': tuple(range(length)),
            '42-14': tuple(two_turn_route(length, 42, 14)),
            '14-42': tuple(two_turn_route(length, 14, 42))}


def settings(length, periods=range(1, 27)):
    """The hole is the zero-based clock index immediately after the skipped cell."""
    for name, route in routes(length).items():
        orders = ('shift-first',) if name == 'identity' else ('shift-first', 'route-first')
        for order in orders:
            for period in periods:
                for hole in (None, *range(1, length)):
                    yield Layout(name, route, order, period, hole)


def phase(layout, output, source):
    clock = source if layout.order == 'shift-first' else output
    return (clock + (layout.hole is not None and clock >= layout.hole)) % layout.period


def observations(ciphertext, cribs, layout, convention):
    rows = shift_observations(ciphertext, cribs, layout.route, layout.order, *convention)
    return ((position - 1, shift) for position, shift in rows)


def fit_observations(rows, period, hole):
    key = [None] * period
    for clock, shift in rows:
        j = (clock + (hole is not None and clock >= hole)) % period
        if key[j] is not None and key[j] != shift:
            return None
        key[j] = shift
    return tuple(key)


def fit(ciphertext, cribs, layout, convention):
    """Find a partial numerical key, using None for each unobserved shift."""
    return fit_observations(observations(ciphertext, cribs, layout, convention),
                            layout.period, layout.hole)


def solutions(ciphertext, cribs, periods=range(1, 27)):
    """Yield every clock skip location, even when nearby holes agree on crib sites."""
    rows = {}
    for layout in settings(len(ciphertext), periods):
        for convention in CONVENTIONS:
            label = layout.route_name, layout.order, convention
            if label not in rows:
                rows[label] = tuple(observations(ciphertext, cribs, layout, convention))
            key = fit_observations(rows[label], layout.period, layout.hole)
            if key is not None:
                yield layout, convention, key


def encrypt(plaintext, layout, convention, key):
    plain, cipher, sign = convention
    return ''.join(cipher[(key[phase(layout, out, src)] - sign * plain.index(plaintext[src])) % 26]
                   for out, src in enumerate(layout.route))


def decode(ciphertext, layout, convention, key):
    plain, cipher, sign = convention
    result = ['?'] * len(ciphertext)
    for out, src in enumerate(layout.route):
        shift = key[phase(layout, out, src)]
        if shift is not None:
            result[src] = plain[sign * (shift - cipher.index(ciphertext[out])) % 26]
    return ''.join(result)


def rank_completions(ciphertext, cribs, layout, convention, partial):
    """Exhaust the unobserved phases and score only trigrams touching a hidden site."""
    fixed = {p - 1 for p, _ in cribs}
    starts = [i for i in range(len(ciphertext) - 2) if not {i, i + 1, i + 2} <= fixed]
    missing = [j for j, shift in enumerate(partial) if shift is None]
    weights = trigram_table()
    best = None
    for fill in product(range(26), repeat=len(missing)):
        key = list(partial)
        for j, shift in zip(missing, fill):
            key[j] = shift
        reading = decode(ciphertext, layout, convention, key)
        value = score(reading, starts, weights)
        if best is None or value > best[0]:
            best = value, reading, tuple(key)
    if encrypt(best[1], layout, convention, best[2]) != ciphertext:
        raise AssertionError('Recovered completion does not reproduce the ciphertext')
    return best


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--shuffles', type=int, default=0,
                        help='repeat the crib search on this many inventory-preserving shuffles')
    args = parser.parse_args()
    if args.shuffles < 0:
        parser.error('shuffles must be nonnegative')
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    counts = Counter()
    for layout, convention, key in solutions(ciphertext, cribs):
        missing = key.count(None)
        print('Fit:', layout.route_name, layout.order, layout.period, 'zero-based hole', layout.hole,
              convention, key, decode(ciphertext, layout, convention, key))
        if missing <= 3:
            print('Highest-scoring completion:', rank_completions(ciphertext, cribs, layout, convention, key))
        counts[layout.route_name, layout.order, layout.hole is not None, layout.period, missing] += 1
    print('Route, order, skipped phase, period, free key phases, compatible settings')
    for row, n in sorted(counts.items()):
        print(*row, n)
    print('Total compatible:', sum(counts.values()))
    print('Fully crib-determined keys:', sum(n for row, n in counts.items() if row[-1] == 0))
    if args.shuffles:
        rng = Random(1102601)
        controls = Counter()
        for _ in range(args.shuffles):
            shuffled = ''.join(rng.sample(ciphertext, len(ciphertext)))
            periods = [l.period for l, _, _ in solutions(shuffled, cribs)]
            controls[min(periods, default=0)] += 1
        print('Earliest fitting period in shuffles (0 means none):', sorted(controls.items()))


if __name__ == '__main__':
    main()
