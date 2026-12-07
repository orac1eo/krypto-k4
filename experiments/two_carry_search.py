"""Optimize unused alphabet letters with the wheel schedule and crib ranks fixed."""

import argparse
import json
from math import exp, gcd
from random import Random

from english_model import trigram_table
from gromark_search import _scored_starts
from independent_wheels import components_for
from periods import DEFAULT_INPUT, read_cribs
from two_carry_wheels import complete_alphabets, model, scan


UNITS = tuple(x for x in range(26) if gcd(x, 26) == 1)


def representative(setting):
    q, r, *coefficients = setting
    return min((q, r, *(x * unit % 26 for x in coefficients)) for unit in UNITS)


def optimize(ciphertext, cribs, setting, alphabets, seed=16013, restarts=3, proposals=3000, order=3, warm_start=False):
    """Keep every observed alphabet rank fixed and swap only unobserved letters."""
    if order not in (3, 4):
        raise ValueError('score order must be three or four')
    rng = Random(seed)
    q, r, a, b, d = setting
    shifts = [(a*i + b*(i//q) + d*(i//r)) % 26 for i in range(len(ciphertext))]
    cipher_letters = [ord(c) - 65 for c in ciphertext]
    known = [{p for _, p in cribs}, {ciphertext[i-1] for i, _ in cribs}]
    free = [[i for i, c in enumerate(alphabet) if c not in letters]
            for alphabet, letters in zip(alphabets, known)]
    sides = [side for side in (0, 1) if len(free[side]) >= 2]
    starts = _scored_starts(len(ciphertext), {i-1 for i, _ in cribs})
    weights = trigram_table()
    if order == 4:
        from fourgram_model import fourgram_table
        known_positions = {i-1 for i, _ in cribs}
        starts = [i for i in range(len(ciphertext) - 3)
                  if any(j not in known_positions for j in range(i, i+4))]
        weights = fourgram_table()
    best = None

    def evaluate(plain, cipher):
        inverse = [0] * 26
        for rank, letter in enumerate(cipher):
            inverse[letter] = rank
        reading = [plain[(inverse[c] - k) % 26] for c, k in zip(cipher_letters, shifts)]
        if order == 3:
            value = sum(weights[676*reading[i] + 26*reading[i+1] + reading[i+2]] for i in starts)
        else:
            value = sum(weights[17576*reading[i] + 676*reading[i+1] + 26*reading[i+2] + reading[i+3]]
                        for i in starts)
        return value, reading

    for restart in range(restarts):
        rows = [[ord(c) - 65 for c in alphabet] for alphabet in alphabets]
        for side in (0, 1):
            if warm_start and restart == 0:
                continue
            shuffled = rng.sample([rows[side][i] for i in free[side]], len(free[side]))
            for i, value in zip(free[side], shuffled):
                rows[side][i] = value
        current, reading = evaluate(*rows)
        for step in range(proposals + 1):
            if best is None or current > best['score']:
                best = {'score': current, 'setting': setting,
                        'alphabets': [''.join(chr(65+x) for x in row) for row in rows],
                        'reading': ''.join(chr(65+x) for x in reading)}
            if step == proposals or not sides:
                break
            side = rng.choice(sides)
            i, j = rng.sample(free[side], 2)
            rows[side][i], rows[side][j] = rows[side][j], rows[side][i]
            candidate, candidate_reading = evaluate(*rows)
            temperature = 3000 * (0.02 ** (step / proposals))
            delta = candidate - current
            if delta >= 0 or rng.random() < exp(delta / temperature):
                current, reading = candidate, candidate_reading
            else:
                rows[side][i], rows[side][j] = rows[side][j], rows[side][i]
    plain, cipher = best['alphabets']
    encrypted = ''.join(cipher[(plain.index(p) + k) % 26] for p, k in zip(best['reading'], shifts))
    if encrypted != ciphertext or any(best['reading'][i-1] != p for i, p in cribs):
        raise AssertionError('Optimized reading failed crib or ciphertext verification')
    return best


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--restarts', type=int, default=3)
    parser.add_argument('--proposals', type=int, default=3000)
    parser.add_argument('--order', type=int, choices=(3, 4), default=3)
    args = parser.parse_args()
    if args.restarts < 1 or args.proposals < 1:
        parser.error('search budgets must be positive')
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    _, settings = scan(ciphertext, cribs)
    representatives = sorted({representative(setting) for setting in settings})
    graph = components_for(ciphertext, cribs)
    results = []
    for index, setting in enumerate(representatives):
        components, _ = model(graph, setting[0], setting[1])
        alphabets = complete_alphabets(components, setting[2:])
        if alphabets is None:
            raise AssertionError('Unit scaling lost a feasible alphabet pair')
        results.append(optimize(ciphertext, cribs, setting, alphabets, 16013 + index,
                                args.restarts, args.proposals, args.order))
    print(json.dumps({'labelled_schedules': len(settings), 'unit_orbits': len(representatives),
                      'seed_base': 16013, 'score_order': args.order, 'restarts': args.restarts, 'proposals': args.proposals,
                      'top': sorted(results, key=lambda row: row['score'], reverse=True)[:10]}, indent=2))


if __name__ == '__main__':
    main()
