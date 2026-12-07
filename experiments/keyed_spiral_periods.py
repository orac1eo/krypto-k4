"""All periods 1–26 for the fixed spiral plus unknown eight-column key."""
import argparse
from collections import Counter
import hashlib
from itertools import islice, permutations, product
import json
from pathlib import Path
from time import perf_counter

from keyed_spiral_periodic import composed_route
from material_clue import CONVENTIONS
from periods import DEFAULT_INPUT, read_cribs


def rules(cribs, period):
    """Equality pairs plus exact ranks; clues are sorted in plaintext order."""
    first, all_seen = {}, {}
    train_rules, joint_rules, predictions = [], [], []
    for j, (position, _) in enumerate(cribs):
        phase = (position-1) % period
        if position < 40:
            if phase in first:
                train_rules.append((j, first[phase]))
            else:
                first[phase] = j
        elif phase in first:
            predictions.append((j, first[phase]))
        if phase in all_seen:
            joint_rules.append((j, all_seen[phase]))
        else:
            all_seen[phase] = j
    return {'training_rules': train_rules, 'joint_rules': joint_rules, 'predictions': predictions,
            'training_rank': len(first), 'crib_rank': len(all_seen), 'free_slots': period-len(all_seen)}


def verdict(values, specification):
    trained = all(values[a] == values[b] for a, b in specification['training_rules'])
    if not trained:
        return 0
    joint = all(values[a] == values[b] for a, b in specification['joint_rules'])
    conflict = any(values[a] != values[b] for a, b in specification['predictions'])
    return 1+2*joint+4*conflict


def recover(ciphertext, cribs, route, period, convention, values):
    plain, cipher, sign = CONVENTIONS[convention]
    key = [None]*period
    for (i, _), value in zip(cribs, values):
        phase = (i-1) % period
        if key[phase] not in (None, value):
            raise ValueError('Contradictory phase')
        key[phase] = value
    inverse = [0]*len(route)
    for j, i in enumerate(route):
        inverse[i] = j
    ranks = [cipher.index(ch) for ch in ciphertext]
    def decode(k):
        return ''.join('?' if k[i % period] is None else plain[sign*(k[i % period]-ranks[inverse[i]]) % 26]
                       for i in range(len(route)))
    mask = decode(key)
    assert all(mask[i-1] == ch for i, ch in cribs)
    free = [i for i, value in enumerate(key) if value is None]
    readings = None
    if len(free) <= 2:
        readings = []
        for offsets in product(range(26), repeat=len(free)):
            complete = key.copy()
            for i, value in zip(free, offsets):
                complete[i] = value
            reading = decode(complete)
            encoded = ''.join(cipher[(complete[i % period]-sign*plain.index(reading[i])) % 26] for i in route)
            assert encoded == ciphertext
            readings.append(reading)
        assert len(set(readings)) == 26**len(free)
    return {'key_mask': ''.join('?' if x is None else chr(65+x) for x in key),
            'forced_mask': mask, 'complete_count': 26**len(free), 'readings': readings}


def run(limit=None):
    started = perf_counter()
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    specs = {p: rules(cribs, p) for p in range(1, 27)}
    counts = {p: Counter() for p in specs}
    digest = hashlib.sha256()
    survivors = []
    rank_cipher = [[cipher.index(ch) for ch in ciphertext] for _, cipher, _ in CONVENTIONS]
    rank_plain = [[sign*plain.index(ch) for _, ch in cribs] for plain, _, sign in CONVENTIONS]
    orders = 0
    for order_index, order in enumerate(islice(permutations(range(8)), limit)):
        orders += 1
        route = composed_route(len(ciphertext), order)
        inverse = [0]*len(route)
        for j, i in enumerate(route):
            inverse[i] = j
        values = [[(c[inverse[i-1]]+p) % 26 for (i, _), p in zip(cribs, ps)]
                  for c, ps in zip(rank_cipher, rank_plain)]
        for period, spec in specs.items():
            statuses = []
            for convention, val in enumerate(values):
                status = verdict(val, spec)
                statuses.append(status)
                count = counts[period]
                count['settings'] += 1
                count['training_fits'] += bool(status & 1)
                count['joint_fits'] += bool(status & 2)
                count['marginal_conflicts'] += bool(status & 4)
                count['joint_only_conflicts'] += status == 1
                if status & 2:
                    survivors.append({'order_index': order_index, 'period': period, 'convention': convention,
                                      **recover(ciphertext, cribs, route, period, convention, val)})
            digest.update(bytes(statuses))
    return {'orders': orders, 'source_related_periods': [8, 9, 10], 'period_specs': specs,
            'summary': counts, 'outcome_sha256': digest.hexdigest(), 'survivors': survivors,
            'seconds': perf_counter()-started}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--limit', type=int)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run(args.limit)
    print(json.dumps({k: result[k] for k in ('orders', 'summary', 'seconds')}, indent=2))
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
