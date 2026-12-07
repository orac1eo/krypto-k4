"""Exact periodic-key fits around a spiral and an unknown eight-column order."""
import argparse
from collections import Counter
import hashlib
from itertools import islice, permutations, product
import json
from pathlib import Path
from time import perf_counter

from column_order import grid_route
from material_clue import CONVENTIONS
from periods import DEFAULT_INPUT, read_cribs
from spiral_periodic_keys import spiral
from spiral_phase_graph import PhaseGraph, analyze

SECONDS = (1, 4, 5, 6, 7)


def composed_route(length, order):
    first = spiral(length, 12, 1, True)
    return tuple(first[i] for i in grid_route(length, order, set()))


def complete_readings(ciphertext, cribs, route, periods, convention):
    """Enumerate image coordinates, removing both crib and full-graph gauges."""
    p, q = periods
    inverse = [0]*len(route)
    edges = [(i % p, p+j % q) for j, i in enumerate(route)]
    for j, i in enumerate(route):
        inverse[i] = j
    plain, cipher, sign = CONVENTIONS[convention]
    cribs = sorted(cribs)
    graph = PhaseGraph([edges[inverse[i-1]] for i, _ in cribs], p+q)
    full = PhaseGraph(edges, p+q)
    values = [(cipher.index(ciphertext[inverse[i-1]])+sign*plain.index(ch)) % 26 for i, ch in cribs]
    if graph.conflict(values):
        raise ValueError('Inconsistent clues')
    anchors = {}
    for vertex in range(p+q):
        anchors.setdefault(full.component[vertex], graph.component[vertex])
    free = sorted(set(graph.component)-set(anchors.values()))
    if len(free) != full.rank-graph.rank:
        raise AssertionError('Image dimension disagrees with graph gauges')
    if len(free) > 2:
        return None
    base = graph.node_values(values)
    readings = []
    for offsets in product(range(26), repeat=len(free)):
        shift = dict(zip(free, offsets))
        nodes = [(v+shift.get(graph.component[i], 0)) % 26 for i, v in enumerate(base)]
        keys = nodes[:p]+[(-v) % 26 for v in nodes[p:]]
        reading = ['']*len(route)
        for j, i in enumerate(route):
            k = (keys[i % p]+keys[p+j % q]) % 26
            reading[i] = plain[sign*(k-cipher.index(ciphertext[j])) % 26]
        reading = ''.join(reading)
        encoded = ''.join(cipher[(keys[i % p]+keys[p+j % q]-sign*plain.index(reading[i])) % 26]
                          for j, i in enumerate(route))
        assert encoded == ciphertext and all(reading[i-1] == ch for i, ch in cribs)
        readings.append({'keys': keys, 'reading': reading})
    assert len({r['reading'] for r in readings}) == 26**len(free)
    return readings


def run(limit=None):
    started = perf_counter()
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    counters = {q: Counter() for q in SECONDS}
    ranks = Counter()
    digest = hashlib.sha256()
    survivors, examples = [], {}
    orders = 0
    for order in islice(permutations(range(8)), limit):
        orders += 1
        route = composed_route(len(ciphertext), order)
        for q in SECONDS:
            case = analyze(ciphertext, cribs, route, (9, q))
            ranks[q, case['full_rank'], case['training_rank'], case['crib_rank']] += 1
            digest.update((json.dumps([order, q, case], separators=(',', ':'))+'\n').encode('ascii'))
            for result in case['outcomes']:
                count = counters[q]
                count['settings'] += 1
                count['training_fits'] += result['training_fits']
                count['joint_fits'] += result['joint_fits']
                if result['training_fits']:
                    count['with_holdout_predictions'] += bool(result['predicted_holdout_positions'])
                    count['marginal_conflicts'] += bool(result['holdout_conflicts'])
                    count['joint_only_conflicts'] += not result['joint_fits'] and not result['holdout_conflicts']
                if result['joint_fits']:
                    completions = complete_readings(ciphertext, cribs, route, (9, q), result['convention'])
                    survivors.append({'order': order, 'second_period': q, **result, 'complete_readings': completions})
                else:
                    examples.setdefault((q, result['convention'], result['contradiction']['scope']),
                                        {'order': order, 'second_period': q, **result})
    return {'orders': orders, 'summary_by_second_period': counters, 'outcome_sha256': digest.hexdigest(),
            'rank_counts': [list(k)+[v] for k, v in sorted(ranks.items())],
            'survivors': survivors, 'certificate_examples': list(examples.values()), 'seconds': perf_counter()-started}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--limit', type=int)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run(args.limit)
    print(json.dumps({k: result[k] for k in ('orders', 'summary_by_second_period', 'seconds')}, indent=2))
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
