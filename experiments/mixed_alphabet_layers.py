"""Solve two periodic layers separated by a fixed alphabet-rank conversion."""

import argparse
from collections import Counter
from itertools import product
import json
import math
from pathlib import Path
from time import perf_counter

from interleaved_periodic_keys import PERIODS, routes
from material_clue import CONVENTIONS
from periods import ALPHABETS, DEFAULT_INPUT, read_cribs


def conversions():
    ordinary, keyed = ALPHABETS.values()
    return {'ordinary-to-keyed': tuple(keyed.index(c) for c in ordinary),
            'keyed-to-ordinary': tuple(ordinary.index(c) for c in keyed)}


def solve_constraints(observations, p, q, permutation):
    """Rows are (U phase, V phase, signed plaintext rank, ciphertext rank)."""
    size = len(permutation)
    if sorted(permutation) != list(range(size)):
        raise ValueError('Conversion must be a permutation')
    inverse = [0]*size
    for i, value in enumerate(permutation):
        inverse[value] = i
    adjacency = [[] for _ in range(p)]
    unary = [set(range(size)) for _ in range(p)]
    first = {}
    for x, v, base, cipher in observations:
        if v not in first:
            first[v] = (x, base, cipher)
            continue
        y, other, prior = first[v]
        # F(base+U[x])-F(other+U[y]) = cipher-prior.
        mapping = tuple((inverse[(permutation[(base+a) % size]-cipher+prior) % size]-other) % size
                        for a in range(size))
        if x == y:
            unary[x].intersection_update(a for a, b in enumerate(mapping) if a == b)
        else:
            backward = [0]*size
            for a, b in enumerate(mapping):
                backward[b] = a
            adjacency[x].append((y, mapping))
            adjacency[y].append((x, tuple(backward)))
    components, seen = [], set()
    probes = 0
    for root in range(p):
        if root in seen:
            continue
        vertices, stack = set(), [root]
        while stack:
            vertex = stack.pop()
            if vertex in vertices:
                continue
            vertices.add(vertex)
            stack.extend(neighbor for neighbor, _ in adjacency[vertex])
        seen.update(vertices)
        alternatives = []
        for value in range(size):
            probes += 1
            assigned, stack, valid = {root: value}, [root], True
            while stack and valid:
                vertex = stack.pop()
                if assigned[vertex] not in unary[vertex]:
                    valid = False
                    break
                for neighbor, mapping in adjacency[vertex]:
                    required = mapping[assigned[vertex]]
                    if neighbor in assigned:
                        if assigned[neighbor] != required:
                            valid = False
                            break
                    else:
                        assigned[neighbor] = required
                        stack.append(neighbor)
            if valid:
                alternatives.append(tuple(assigned[v] for v in sorted(vertices)))
        components.append({'slots': sorted(vertices), 'assignments': alternatives})
    first_count = math.prod(len(c['assignments']) for c in components)
    free_second = sorted(set(range(q))-set(first))
    return {'components': components, 'root_probes': probes,
            'first_key_assignments': first_count, 'free_second_slots': free_second,
            'complete_key_assignments': first_count*size**len(free_second)}


def key_assignments(result, observations, permutation, p, q):
    """Enumerate every complete assignment; callers choose when output is useful."""
    size = len(permutation)
    for choices in product(*(c['assignments'] for c in result['components'])):
        first = [0]*p
        for component, values in zip(result['components'], choices):
            for slot, value in zip(component['slots'], values):
                first[slot] = value
        second = [None]*q
        for x, v, base, cipher in observations:
            value = (cipher-permutation[(base+first[x]) % size]) % size
            if second[v] is not None and second[v] != value:
                raise AssertionError('Propagated assignment violates an observation')
            second[v] = value
        for values in product(range(size), repeat=len(result['free_second_slots'])):
            complete = second.copy()
            for slot, value in zip(result['free_second_slots'], values):
                complete[slot] = value
            yield tuple(first), tuple(complete)


def observed_rows(ciphertext, cribs, route, periods, convention):
    plain, cipher, sign = convention
    p, q = periods
    inverse = [0]*len(route)
    for j, source in enumerate(route):
        inverse[source] = j
    return [( (i-1) % p, inverse[i-1] % q, -sign*plain.index(letter) % 26,
             cipher.index(ciphertext[inverse[i-1]])) for i, letter in cribs]


def reading(ciphertext, route, convention, permutation, first, second):
    plain, cipher, sign = convention
    inverse = [0]*26
    for i, value in enumerate(permutation):
        inverse[value] = i
    text = ['']*len(route)
    for j, source in enumerate(route):
        value = inverse[(cipher.index(ciphertext[j])-second[j % len(second)]) % 26]
        text[source] = plain[-sign*(value-first[source % len(first)]) % 26]
    return ''.join(text)


def encrypt(text, route, convention, permutation, first, second):
    plain, cipher, sign = convention
    return ''.join(cipher[(permutation[(-sign*plain.index(text[source])+first[source % len(first)]) % 26]
                           +second[j % len(second)]) % 26] for j, source in enumerate(route))


def run():
    started = perf_counter()
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    records, counts = [], Counter()
    for name, route in routes(len(ciphertext)).items():
        for periods in product(PERIODS, repeat=2):
            for conversion, permutation in conversions().items():
                for index, convention in enumerate(CONVENTIONS):
                    rows = observed_rows(ciphertext, cribs, route, periods, convention)
                    result = solve_constraints(rows, *periods, permutation)
                    training_rows = observed_rows(ciphertext, [(i, letter) for i, letter in cribs if i < 40],
                                                  route, periods, convention)
                    training = solve_constraints(training_rows, *periods, permutation)
                    record = {'route': name, 'periods': periods, 'conversion': conversion,
                              'convention': index, 'training_key_assignments': training['complete_key_assignments'], **result}
                    counts['settings'] += 1
                    counts['root_probes'] += result['root_probes']
                    counts['training_root_probes'] += training['root_probes']
                    counts['training_fits'] += training['complete_key_assignments'] > 0
                    counts['fitting_settings'] += result['complete_key_assignments'] > 0
                    counts['complete_key_assignments'] += result['complete_key_assignments']
                    if result['complete_key_assignments']:
                        first, second = next(key_assignments(result, rows, permutation, *periods))
                        text = reading(ciphertext, route, convention, permutation, first, second)
                        if encrypt(text, route, convention, permutation, first, second) != ciphertext or any(text[i-1] != p for i, p in cribs):
                            raise AssertionError('Witness fails full verification')
                        record['first_witness'] = {'first_key': first, 'second_key': second, 'reading': text}
                    records.append(record)
    result = {'summary': dict(counts), 'seconds': perf_counter()-started, 'cases': records}
    print(json.dumps({k:v for k,v in result.items() if k != 'cases'}, indent=2))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
