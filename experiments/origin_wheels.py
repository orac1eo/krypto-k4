"""Test two carry clocks started at physically specified earlier positions."""

import argparse
from collections import Counter, defaultdict
from itertools import product
import json

from english_model import DATA
from independent_wheels import components_for
from keyword_wheels import catalogue
from periods import DEFAULT_INPUT, read_cribs
from two_carry_wheels import injective, kernel_vectors


def carry_patterns(origin, length):
    groups = {}
    for period in range(1, origin + length + 1):
        vector = tuple((i + origin) // period - origin // period for i in range(length))
        groups.setdefault(vector, []).append(period)
    return [(periods, vector) for vector, periods in groups.items()]


def symbolic_model(graph, first, second):
    assigned, components = {}, []
    for root in graph:
        if root in assigned:
            continue
        assigned[root] = (0, 0, 0)
        component = {root: assigned[root]}
        stack = [root]
        while stack:
            vertex = stack.pop()
            for other, position, sign in graph[vertex]:
                if other not in assigned:
                    delta = (position, first[position], second[position])
                    value = tuple((x + sign*y) % 26 for x, y in zip(assigned[vertex], delta))
                    assigned[other] = value
                    component[other] = value
                    stack.append(other)
        components.append(component)
    cycles = set()
    for vertex, edges in graph.items():
        for other, position, sign in edges:
            delta = (position, first[position], second[position])
            cycles.add(tuple((x + sign*y - z) % 26 for x, y, z in zip(assigned[vertex], delta, assigned[other])))
    return components, cycles


def keyword_indices(ciphertext, cribs, alphabets):
    rows = [(i-1, p, ciphertext[i-1]) for i, p in cribs]
    representatives, repeats = {}, []
    for j, (_, _, cipher) in enumerate(rows):
        if cipher in representatives:
            repeats.append((representatives[cipher], j))
        else:
            representatives[cipher] = j
    refs = list(representatives.values())
    ranks = {a: {c: i for i, c in enumerate(a)} for a in alphabets}
    plain_index, cipher_index = defaultdict(list), defaultdict(list)
    for alphabet, rank in ranks.items():
        plain_index[tuple((rank[rows[j][1]] - rank[rows[i][1]]) % 26 for i, j in repeats)].append(alphabet)
        values = [rank[rows[i][2]] for i in refs]
        cipher_index[tuple((v-values[0]) % 26 for v in values)].append(alphabet)
    return rows, repeats, refs, ranks, plain_index, cipher_index


def scan_origin(ciphertext, cribs, origin, indices):
    patterns = carry_patterns(origin, len(ciphertext))
    graph = components_for(ciphertext, cribs)
    rows, repeats, refs, ranks, plain_index, cipher_index = indices
    counts, witnesses = Counter(), []
    for i, (first_periods, first) in enumerate(patterns):
        for second_periods, second in patterns[i:]:
            counts['pattern_pairs'] += 1
            components, cycles = symbolic_model(graph, first, second)
            binary, thirteen = list(kernel_vectors(cycles, 2)), list(kernel_vectors(cycles, 13))
            counts['cycle_consistent'] += len(binary) * len(thirteen)
            for x, y in product(binary, thirteen):
                coefficients = tuple((v + 13*((u-v) % 2)) % 26 for u, v in zip(x, y))
                if not injective(components, coefficients):
                    continue
                counts['within_component_injective'] += 1
                a, b, d = coefficients
                shifts = [(a*p + b*first[p] + d*second[p]) % 26 for p, _, _ in rows]
                signature = tuple((shifts[u]-shifts[v]) % 26 for u, v in repeats)
                for plain in plain_index.get(signature, ()):
                    counts['keyword_plain_matches'] += 1
                    values = [(ranks[plain][rows[j][1]] + shifts[j]) % 26 for j in refs]
                    vector = tuple((v-values[0]) % 26 for v in values)
                    for cipher in cipher_index.get(vector, ()):
                        counts['keyword_pair_matches'] += 1
                        constant = (ranks[cipher][rows[refs[0]][2]] - values[0]) % 26
                        full_shifts = [(a*p + b*first[p] + d*second[p] + constant) % 26 for p in range(len(ciphertext))]
                        reading = ''.join(plain[(ranks[cipher][c]-k) % 26] for c, k in zip(ciphertext, full_shifts))
                        if any(reading[p-1] != c for p, c in cribs):
                            raise AssertionError('Keyword witness violates a crib')
                        encoded = ''.join(cipher[(ranks[plain][p]+k) % 26] for p, k in zip(reading, full_shifts))
                        if encoded != ciphertext:
                            raise AssertionError('Keyword witness fails re-encryption')
                        witnesses.append({'periods': [first_periods[0], second_periods[0]], 'coefficients': coefficients,
                                          'constant': constant, 'alphabets': [plain, cipher], 'reading': reading})
    counts.setdefault('keyword_plain_matches', 0)
    counts.setdefault('keyword_pair_matches', 0)
    return {'origin': origin, 'period_bound': origin + len(ciphertext),
            'distinct_patterns': len(patterns), 'equivalent_period_groups': [p for p, _ in patterns],
            'counts': dict(counts), 'witnesses': witnesses}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--origins', nargs='+', type=int)
    args = parser.parse_args()
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    k3 = json.loads((DATA / 'k3.json').read_text())
    inscription = json.loads(DEFAULT_INPUT.read_text())['inscription']
    origins = args.origins if args.origins is not None else [0, len(k3['ciphertext']),
                  (inscription['first_row']-1)*31 + inscription['first_column']-1]
    alphabets = catalogue(json.loads((DATA / 'english-words.json').read_text())['counts'])
    indices = keyword_indices(ciphertext, cribs, alphabets)
    print('Catalogue alphabets:', len(alphabets), flush=True)
    for origin in origins:
        print(json.dumps(scan_origin(ciphertext, cribs, origin, indices)), flush=True)


if __name__ == '__main__':
    main()
