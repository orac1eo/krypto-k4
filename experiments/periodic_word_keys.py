"""Exhaust minimum periodic-sum keystreams under a frozen rotated-word key rule."""

import argparse
from collections import defaultdict
from functools import lru_cache
from itertools import product
import json
from pathlib import Path

from english_model import DATA
from material_clue import CONVENTIONS
from periodic_key_sums import design, fit
from periods import ALPHABETS, DEFAULT_INPUT, read_cribs


PERIOD_SETS = ((7, 18), (9, 16), (12, 15), (5, 8, 13),
               (6, 7, 13), (7, 8, 11), (7, 9, 10), (7, 9, 12))
PK8_WORDS = ('METE', 'METER', 'METIER', 'MASTERY')


def reduced_rows(rows, variables, prime):
    matrix = [[x % prime for x in row] for row in rows]
    pivots = []
    for column in range(variables):
        at = len(pivots)
        pivot = next((i for i in range(at, len(matrix)) if matrix[i][column]), None)
        if pivot is None:
            continue
        matrix[at], matrix[pivot] = matrix[pivot], matrix[at]
        scale = pow(matrix[at][column], -1, prime)
        matrix[at] = [x*scale % prime for x in matrix[at]]
        for i, row in enumerate(matrix):
            if i != at:
                factor = row[column]
                matrix[i] = [(a-factor*b) % prime for a, b in zip(row, matrix[at])]
        pivots.append(column)
    return matrix[:len(pivots)], pivots


def kernel_basis(rows, variables, prime):
    matrix, pivots = reduced_rows(rows, variables, prime)
    result = []
    for free in range(variables):
        if free not in pivots:
            vector = [0]*variables
            vector[free] = 1
            for row, pivot in zip(matrix, pivots):
                vector[pivot] = -row[free] % prime
            result.append(vector)
    return result


def field_streams(observed, values, full, prime):
    solution = fit(observed, values, prime)
    if solution is None:
        return []
    variables = len(full[0])
    base = [sum(a*b for a, b in zip(row, solution[1])) % prime for row in full]
    kernel = kernel_basis(observed, variables, prime)
    images = [[sum(a*b for a, b in zip(row, vector)) % prime for row in full] for vector in kernel]
    basis, _ = reduced_rows(images, len(full), prime)
    return [tuple((base[i]+sum(c*v[i] for c, v in zip(coefficients, basis))) % prime for i in range(len(full)))
            for coefficients in product(range(prime), repeat=len(basis))]


def word_catalogues(words, periods):
    result = {period: {} for period in periods}
    for word in sorted(set(words) | set(PK8_WORDS)):
        if len(word) not in result:
            continue
        for name, alphabet in ALPHABETS.items():
            values = tuple(alphabet.index(c) for c in word)
            for rotation in range(len(word)):
                key = values[rotation:] + values[:rotation]
                result[len(word)].setdefault(key, (word, name, rotation))
    return result


@lru_cache(maxsize=None)
def component_checks(periods, length):
    full = design(periods, range(1, length+1))
    kernels = [kernel_basis(full, sum(periods), prime) for prime in (2, 13)]
    result, start = [], 0
    for period in periods:
        result.append(tuple(tuple(tuple(row) for row in kernel_basis(
            [vector[start:start+period] for vector in kernel], period, prime))
            for kernel, prime in zip(kernels, (2, 13))))
        start += period
    return result


def signature(key, checks):
    return tuple(tuple(sum(a*b for a, b in zip(row, key)) % prime for row in matrix)
                 for matrix, prime in zip(checks, (2, 13)))


def key_indices(periods, length, catalogues):
    indices = []
    for period, checks in zip(periods, component_checks(periods, length)):
        index = defaultdict(list)
        for key in catalogues[period]:
            index[signature(key, checks)].append(key)
        indices.append(index)
    return indices


def match_words(stream, periods, catalogues, indices=None):
    full = design(periods, range(1, len(stream)+1))
    solutions = [fit(full, stream, prime) for prime in (2, 13)]
    if any(solution is None for solution in solutions):
        raise ValueError('Keystream does not belong to the period-sum space')
    binary, thirteen = [s[1] for s in solutions]
    key = [(v+13*((u-v) % 2)) % 26 for u, v in zip(binary, thirteen)]
    if indices is None:
        indices = key_indices(periods, len(stream), catalogues)
    candidates, start = [], 0
    for period, checks, index in zip(periods, component_checks(periods, len(stream)), indices):
        candidates.append(index.get(signature(key[start:start+period], checks), ()))
        start += period
    matches = []
    for keys in product(*candidates):
        if all(sum(key[i % len(key)] for key in keys) % 26 == value for i, value in enumerate(stream)):
            matches.append(keys)
    return [len(values) for values in candidates], matches


def run():
    words = json.loads((DATA / 'english-words.json').read_text())['counts']
    catalogues = word_catalogues(words, {p for periods in PERIOD_SETS for p in periods})
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    records = []
    for periods in PERIOD_SETS:
        full = design(periods, range(1, len(ciphertext)+1))
        observed = design(periods, [i for i, _ in cribs])
        indices = key_indices(periods, len(ciphertext), catalogues)
        for convention, (plain, cipher, sign) in enumerate(CONVENTIONS):
            values = [(cipher.index(ciphertext[i-1])+sign*plain.index(p)) % 26 for i, p in cribs]
            binary, thirteen = [field_streams(observed, values, full, prime) for prime in (2, 13)]
            if not binary or not thirteen:
                continue
            print('Space', periods, convention, 'full keystreams', len(binary)*len(thirteen), flush=True)
            streams = []
            for x, y in product(binary, thirteen):
                stream = tuple((v+13*((u-v) % 2)) % 26 for u, v in zip(x, y))
                counts, matches = match_words(stream, periods, catalogues, indices)
                witnesses = []
                for keys in matches:
                    reading = ''.join(plain[sign*(k-cipher.index(c)) % 26] for c, k in zip(ciphertext, stream))
                    encoded = ''.join(cipher[(sum(key[i % len(key)] for key in keys)-sign*plain.index(p)) % 26]
                                      for i, p in enumerate(reading))
                    if encoded != ciphertext or any(reading[i-1] != p for i, p in cribs):
                        raise AssertionError('Word-key witness fails verification')
                    witnesses.append({'keys': [catalogues[len(key)][key] for key in keys], 'reading': reading})
                streams.append({'keystream': stream, 'component_word_candidates': counts, 'witnesses': witnesses})
            records.append({'periods': periods, 'convention': convention,
                            'keystream_count': len(streams), 'streams': streams})
    result = {'key_rule': 'one exact-length corpus or PK8 word, cyclic rotation, independently A-Z or KRYPTOS ranks',
              'catalogue_sizes': {p: len(keys) for p, keys in sorted(catalogues.items())},
              'fitting_models': len(records), 'keystreams_tested': sum(r['keystream_count'] for r in records),
              'word_key_witnesses': sum(len(s['witnesses']) for r in records for s in r['streams']), 'models': records}
    print({key: value for key, value in result.items() if key != 'models'}, flush=True)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2) + '\n')
