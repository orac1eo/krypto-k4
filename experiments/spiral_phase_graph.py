"""Fit substitutions on both sides of every spiral using exact phase graphs."""

import argparse
import hashlib
from collections import Counter
from itertools import product
import json
from pathlib import Path
from time import perf_counter

from material_clue import CONVENTIONS
from periods import DEFAULT_INPUT, read_cribs
from spiral_periodic_keys import routes


PERIODS = (4, 5, 6, 7)


class PhaseGraph:
    """Represent U[left] - W[right] = value, with W equal to the negated second key."""
    def __init__(self, edges, vertices):
        self.edges = list(edges)
        parent = list(range(vertices))
        forest = [[] for _ in range(vertices)]
        extra = []

        def root(vertex):
            while parent[vertex] != vertex:
                vertex = parent[vertex]
            return vertex

        for edge, (left, right) in enumerate(self.edges):
            a, b = root(left), root(right)
            if a == b:
                extra.append((edge, left, right))
            else:
                parent[a] = b
                forest[left].append((right, edge, -1))
                forest[right].append((left, edge, 1))
        self.component = [None]*vertices
        self.potential = [None]*vertices
        components = 0
        for vertex in range(vertices):
            if self.component[vertex] is not None:
                continue
            components += 1
            self.component[vertex] = vertex
            self.potential[vertex] = [0]*len(edges)
            stack = [vertex]
            while stack:
                current = stack.pop()
                for other, edge, sign in forest[current]:
                    if self.component[other] is None:
                        self.component[other] = vertex
                        value = self.potential[current].copy()
                        value[edge] += sign
                        self.potential[other] = value
                        stack.append(other)
        self.rank = vertices-components
        self.cycles = []
        for edge, left, right in extra:
            row = [a-b for a, b in zip(self.potential[left], self.potential[right])]
            row[edge] -= 1
            self.cycles.append([(j, value) for j, value in enumerate(row) if value])

    def conflict(self, values):
        for cycle in self.cycles:
            residue = sum(weight*values[edge] for edge, weight in cycle) % 26
            if residue:
                return {'weighted_edges': cycle, 'nonzero_residue_mod26': residue}
        return None

    def node_values(self, values):
        return [sum(a*b for a, b in zip(row, values)) % 26 for row in self.potential]

    def predictions(self, edges, values):
        nodes = self.node_values(values)
        return [(nodes[left]-nodes[right]) % 26 if self.component[left] == self.component[right] else None
                for left, right in edges]


def full_rank(edges, vertices):
    parent = list(range(vertices))

    def root(vertex):
        while parent[vertex] != vertex:
            vertex = parent[vertex]
        return vertex

    rank = 0
    for left, right in edges:
        a, b = root(left), root(right)
        if a != b:
            parent[a] = b
            rank += 1
    return rank


def analyze(ciphertext, cribs, route, periods):
    if sorted(route) != list(range(len(ciphertext))):
        raise ValueError('Route must permute the inscription')
    cribs = sorted(cribs)
    first, second = periods
    inverse = [0]*len(route)
    for output, source in enumerate(route):
        inverse[source] = output
    full_edges = [(source % first, first+output % second) for output, source in enumerate(route)]
    outputs = [inverse[i-1] for i, _ in cribs]
    observed = [full_edges[j] for j in outputs]
    training_indices = [j for j, (i, _) in enumerate(cribs) if i < 40]
    holdout_indices = [j for j, (i, _) in enumerate(cribs) if i >= 40]
    training = PhaseGraph([observed[j] for j in training_indices], first+second)
    joint = PhaseGraph(observed, first+second)
    rank = full_rank(full_edges, first+second)
    outcomes = []
    for convention, (plain, cipher, sign) in enumerate(CONVENTIONS):
        values = [(cipher.index(ciphertext[j])+sign*plain.index(p)) % 26 for j, (_, p) in zip(outputs, cribs)]
        train_values = [values[j] for j in training_indices]
        certificate = training.conflict(train_values)
        trained = certificate is None
        result = {'convention': convention, 'training_fits': trained, 'joint_fits': False}
        if trained:
            predictions = training.predictions([observed[j] for j in holdout_indices], train_values)
            result['predicted_holdout_positions'] = [cribs[j][0] for j, k in zip(holdout_indices, predictions) if k is not None]
            result['holdout_conflicts'] = [cribs[j][0] for j, k in zip(holdout_indices, predictions)
                                          if k is not None and k != values[j]]
            certificate = joint.conflict(values)
            result['joint_fits'] = certificate is None
        if certificate is not None:
            certificate['scope'] = 'all clues' if trained else 'first fragment'
            certificate['plaintext_positions'] = [i for i, _ in cribs] if trained else [cribs[j][0] for j in training_indices]
            result['contradiction'] = certificate
        else:
            predictions = joint.predictions([full_edges[j] for j in inverse], values)
            mask = ''.join('?' if k is None else plain[sign*(k-cipher.index(ciphertext[inverse[i]])) % 26]
                           for i, k in enumerate(predictions))
            nodes = joint.node_values(values)
            shifts = [(nodes[left]-nodes[right]) % 26 for left, right in full_edges]
            reading = ['']*len(route)
            for j, source in enumerate(route):
                reading[source] = plain[sign*(shifts[j]-cipher.index(ciphertext[j])) % 26]
            reading = ''.join(reading)
            encoded = ''.join(cipher[(k-sign*plain.index(reading[source])) % 26] for k, source in zip(shifts, route))
            if encoded != ciphertext or any(reading[i-1] != p for i, p in cribs):
                raise AssertionError('Phase-graph witness fails re-encryption')
            result.update(forced_mask=mask, distinct_full_shifts=26**(rank-joint.rank),
                          particular_reading=reading, particular_keys=nodes[:first]+[(-x) % 26 for x in nodes[first:]])
        outcomes.append(result)
    return {'periods': periods, 'full_rank': rank, 'training_rank': training.rank,
            'crib_rank': joint.rank, 'outcomes': outcomes}


def run():
    started = perf_counter()
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    catalogue = routes(len(ciphertext))
    counts, ranks = Counter(), Counter()
    transcript = hashlib.sha256()
    survivors, examples = [], {}
    for route, label in catalogue.items():
        for periods in product(PERIODS, repeat=2):
            case = analyze(ciphertext, cribs, route, periods)
            ranks[case['full_rank'], case['training_rank'], case['crib_rank']] += 1
            record = [label, periods, case['full_rank'], case['training_rank'], case['crib_rank'],
                      [[o['training_fits'], o['joint_fits'], o.get('predicted_holdout_positions', []),
                        o.get('holdout_conflicts', [])] for o in case['outcomes']]]
            transcript.update((json.dumps(record, separators=(',', ':'))+'\n').encode('ascii'))
            for outcome in case['outcomes']:
                counts['settings'] += 1
                counts['training_fits'] += outcome['training_fits']
                counts['joint_fits'] += outcome['joint_fits']
                if outcome['training_fits']:
                    counts['trained_with_prediction'] += bool(outcome['predicted_holdout_positions'])
                    counts['marginal_conflicts'] += bool(outcome['holdout_conflicts'])
                    counts['joint_only_conflicts'] += not outcome['joint_fits'] and not outcome['holdout_conflicts']
                if outcome['joint_fits']:
                    survivors.append({'route': label, 'periods': periods, **outcome})
                else:
                    key = outcome['convention'], outcome['contradiction']['scope']
                    examples.setdefault(key, {'route': label, 'periods': periods, **outcome})
    return {'routes': len(catalogue), 'route_period_cases': sum(ranks.values()),
            'outcome_sha256': transcript.hexdigest(), 'summary': dict(counts), 'seconds': perf_counter()-started,
            'rank_counts': [list(key)+[value] for key, value in sorted(ranks.items())],
            'survivors': survivors, 'certificate_examples': list(examples.values())}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run()
    print(json.dumps({key: result[key] for key in ('routes', 'summary', 'seconds')}, indent=2))
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
