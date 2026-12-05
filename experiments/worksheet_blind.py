"""Recover omitted-cell worksheet encryptions using only two revealed plaintext spans."""

from collections import Counter, defaultdict
from itertools import product
from random import Random
from string import ascii_uppercase

from english_model import heldout_windows, trigram_table
from language_controls import overlay, score
from periods import DEFAULT_INPUT, read_cribs
from route_transfer import two_turn_route
from worksheet_composition import decode, fit_observations, observations, settings


WIDTHS = ((42, 14), (14, 42))
PERIODS = (3, 5, 9)


def encrypt(text, widths, route_first, key, gap):
    """A gap skips a key cell before zero-based position gap; len(text) skips none."""
    route = two_turn_route(len(text), *widths)

    def transpose(s):
        return ''.join(s[i] for i in route)

    def add(s):
        shifts = list(key) * (len(s) // len(key) + 2)
        del shifts[gap]
        return ''.join(ascii_uppercase[(ord(p) - 65 + k) % 26] for p, k in zip(s, shifts))

    return add(transpose(text)) if route_first else transpose(add(text))


def candidates(ciphertext, cribs):
    """Group every fitting labelled procedure by the full reading it produces."""
    n = len(ciphertext)
    readings = defaultdict(set)
    rows = {}
    convention = ascii_uppercase, ascii_uppercase, -1
    for layout in settings(n, PERIODS):
        if layout.route_name == 'identity':
            continue
        label = layout.route_name, layout.order
        if label not in rows:
            rows[label] = tuple(observations(ciphertext, cribs, layout, convention))
        partial = fit_observations(rows[label], layout.period, layout.hole)
        if partial is None:
            continue
        missing = [i for i, k in enumerate(partial) if k is None]
        for fill in product(range(26), repeat=len(missing)):
            key = list(partial)
            for i, k in zip(missing, fill):
                key[i] = k
            text = decode(ciphertext, layout, convention, key)
            widths = tuple(int(w) for w in layout.route_name.split('-'))
            gap = n if layout.hole is None else layout.hole
            readings[text].add((widths, layout.order == 'route-first', tuple(key), gap))
    return readings


def rank(ciphertext, cribs):
    readings = candidates(ciphertext, cribs)
    known = {p - 1 for p, _ in cribs}
    starts = [i for i in range(len(ciphertext) - 2) if any(j not in known for j in range(i, i + 3))]
    table = trigram_table()
    return sorted(((score(text, starts, table), text) for text in readings), reverse=True), readings


def benchmark():
    _, cribs = read_cribs(DEFAULT_INPUT)
    totals = defaultdict(Counter)
    for trial, passage in enumerate(heldout_windows().values()):
        rng = Random(11037 + trial)
        widths = WIDTHS[trial % 2]
        route_first = bool((trial // 2) % 2)
        key = tuple(rng.randrange(26) for _ in range(PERIODS[trial // 4]))
        gap = rng.randrange(1, 97)
        for style, truth in [('natural', passage), ('inserted', overlay(passage, cribs))]:
            known = [(p, truth[p - 1]) for p, _ in cribs]
            ciphertext = encrypt(truth, widths, route_first, key, gap)
            visible = {p for p, _ in known}
            hidden = [p for p in range(len(truth)) if p + 1 not in visible]
            # Corrupt just one hidden plaintext position's ciphertext equivalent.
            output = two_turn_route(len(truth), *widths).index(hidden[trial])
            damaged = ciphertext[:output] + ascii_uppercase[(ord(ciphertext[output]) - 64) % 26] + ciphertext[output + 1:]
            for arm, observed in [('clean', ciphertext), ('damaged', damaged)]:
                ranked, readings = rank(observed, known)
                total = totals[style, arm]
                total['trials'] += 1
                total['fits'] += bool(ranked)
                total['distinct readings'] += len(ranked)
                if ranked:
                    best, result = ranked[0]
                    total['unique top score'] += sum(s == best for s, _ in ranked) == 1
                    total['exact'] += result == truth
                    total['truth present'] += truth in readings
                    total['hidden correct'] += sum(result[i] == truth[i] for i in hidden)
                    total['unique procedure correct'] += readings[result] == {(widths, route_first, key, gap)}
    return totals


if __name__ == '__main__':
    for arm, totals in benchmark().items():
        print(*arm, dict(totals))
    cipher, cribs = read_cribs(DEFAULT_INPUT)
    print('Actual K4 distinct readings:', len(candidates(cipher, cribs)))
