"""Exact invertible Hill constraints before the fixed spiral and column family."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import islice, permutations, product
import json
from pathlib import Path
from time import perf_counter

from field_factorization import PrimeFactor
from keyed_spiral_periodic import composed_route
from periods import ALPHABETS, DEFAULT_INPUT, read_cribs


def determinant(matrix):
    a, b, c = matrix
    return (a[0] * (b[1]*c[2] - b[2]*c[1])
            - a[1] * (b[0]*c[2] - b[2]*c[0])
            + a[2] * (b[0]*c[1] - b[1]*c[0]))


def row_generators(factor, values):
    """Actual affine solutions spanning all feasible matrix-row projections."""
    base = factor.solve(values)
    if base is None:
        raise ValueError('The row system is inconsistent')
    result = [base]
    for free in range(factor.width):
        if free in factor.pivots:
            continue
        direction = [0] * factor.width
        direction[free] = 1
        for row, pivot in zip(factor.reduced, factor.pivots):
            direction[pivot] = -row[free] % factor.prime
        result.append([(a+b) % factor.prime for a, b in zip(base, direction)])
    return result


def invertible_rows(factors, values, prime):
    generators = [row_generators(factor, rhs) for factor, rhs in zip(factors, values)]
    for rows in product(*generators):
        if determinant([row[:3] for row in rows]) % prime:
            return [list(row) for row in rows]
    return None


def inverse_matrix(matrix):
    inverse_det = pow(determinant(matrix) % 26, -1, 26)
    inverse = [[0]*3 for _ in range(3)]
    for row in range(3):
        for column in range(3):
            others_r = [i for i in range(3) if i != column]
            others_c = [i for i in range(3) if i != row]
            minor = (matrix[others_r[0]][others_c[0]] * matrix[others_r[1]][others_c[1]]
                     - matrix[others_r[0]][others_c[1]] * matrix[others_r[1]][others_c[0]])
            inverse[row][column] = ((-1)**(row+column) * minor * inverse_det) % 26
    return inverse


def witness(ciphertext, cribs, route, plain_alphabet, cipher_alphabet, rows):
    unroute = [0] * len(route)
    for output, source in enumerate(route):
        unroute[source] = cipher_alphabet.index(ciphertext[output])
    matrix = [row[:3] for row in rows]
    bias = [row[3] if len(row) == 4 else 0 for row in rows]
    decoded = []
    for start in range(0, len(route)-len(route) % 3, 3):
        block = unroute[start:start+3]
        decoded.extend((sum(a*b for a, b in zip(row, block))+offset) % 26
                       for row, offset in zip(matrix, bias))
    decoded.extend(unroute[len(decoded):])
    reading = ''.join(plain_alphabet[value] for value in decoded)
    forward = inverse_matrix(matrix)
    encoded = []
    for start in range(0, len(decoded)-len(decoded) % 3, 3):
        block = [(value-offset) % 26 for value, offset in zip(decoded[start:start+3], bias)]
        encoded.extend(sum(a*b for a, b in zip(row, block)) % 26 for row in forward)
    encoded.extend(decoded[len(encoded):])
    rebuilt = ''.join(cipher_alphabet[encoded[source]] for source in route)
    if rebuilt != ciphertext or any(reading[position-1] != letter for position, letter in cribs):
        raise AssertionError('Hill witness fails complete verification')
    return {'inverse_matrix': matrix, 'inverse_bias': bias, 'reading': reading}


def analyze_route(ciphertext, cribs, route):
    if sorted(route) != list(range(len(ciphertext))):
        raise ValueError('Expected a complete route permutation')
    observations = sorted(cribs)
    positions = [[position for position, _ in observations if (position-1) % 3 == row]
                 for row in range(3)]
    letters = [[letter for position, letter in observations if (position-1) % 3 == row]
               for row in range(3)]
    training_sizes = [sum(position < 40 for position in group) for group in positions]
    output = []
    for cipher_name, cipher in ALPHABETS.items():
        unrouted = [0]*len(route)
        for j, source in enumerate(route):
            unrouted[source] = cipher.index(ciphertext[j])
        blocks = [[unrouted[(position-1)//3*3:(position-1)//3*3+3] for position in group]
                  for group in positions]
        for affine in (False, True):
            matrices = [[row + ([1] if affine else []) for row in group] for group in blocks]
            cache = {}

            def factor(stage, prime, row):
                key = stage, prime, row
                if key not in cache:
                    selected = matrices[row][:training_sizes[row]] if stage == 'first' else matrices[row]
                    cache[key] = PrimeFactor(selected, prime)
                return cache[key]

            for plain_name, plain in ALPHABETS.items():
                rhs = [[plain.index(letter) for letter in group] for group in letters]
                result = {'plain_alphabet': plain_name, 'cipher_alphabet': cipher_name,
                          'affine': affine, 'training_fits': False, 'joint_linear_fits': False,
                          'invertible_fits': False}
                failed = False
                for stage in ('first', 'joint'):
                    selected_rhs = [values[:count] for values, count in zip(rhs, training_sizes)] if stage == 'first' else rhs
                    for prime in (2, 13):
                        for row in range(3):
                            reduction = factor(stage, prime, row)
                            if not reduction.consistent(selected_rhs[row]):
                                weights = next(weights for weights in reduction.transform[reduction.rank:]
                                               if sum(a*b for a, b in zip(weights, selected_rhs[row])) % prime)
                                result['rejection'] = {'stage': stage, 'prime': prime, 'row': row,
                                                       'weights': weights,
                                                       'positions': positions[row][:training_sizes[row]] if stage == 'first' else positions[row],
                                                       'residue': sum(a*b for a, b in zip(weights, selected_rhs[row])) % prime}
                                failed = True
                                break
                        if failed:
                            break
                    if failed:
                        break
                    result['training_fits' if stage == 'first' else 'joint_linear_fits'] = True
                if not failed:
                    keys = []
                    ranks = []
                    for prime in (2, 13):
                        factors = [factor('joint', prime, row) for row in range(3)]
                        ranks.append([f.rank for f in factors])
                        key = invertible_rows(factors, rhs, prime)
                        if key is None:
                            result['rejection'] = {'stage': 'invertibility', 'prime': prime}
                            failed = True
                            break
                        keys.append(key)
                    result['ranks'] = ranks
                    if not failed:
                        rows = [[(v+13*((u-v) % 2)) % 26 for u, v in zip(binary, thirteen)]
                                for binary, thirteen in zip(*keys)]
                        result['invertible_fits'] = True
                        result['witness'] = witness(ciphertext, cribs, route, plain, cipher, rows)
                        result['linear_free_dimensions'] = [3*(3+affine)-sum(group) for group in ranks]
                output.append(result)
    return output


def run(limit=None):
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    counts = {False: Counter(), True: Counter()}
    rejections = Counter()
    digest = sha256()
    examples, survivors = {}, []
    started = perf_counter()
    orders = 0
    for order in islice(permutations(range(8)), limit):
        orders += 1
        results = analyze_route(ciphertext, cribs, composed_route(97, order))
        digest.update((json.dumps([order, results], sort_keys=True, separators=(',', ':'))+'\n').encode('ascii'))
        for result in results:
            counts[result['affine']].update({name: int(result[name]) for name in
                                           ('training_fits', 'joint_linear_fits', 'invertible_fits')})
            counts[result['affine']]['settings'] += 1
            if result['invertible_fits']:
                survivors.append({'order': order, **result})
            else:
                rejection = result['rejection']
                label = result['affine'], rejection['stage'], rejection['prime'], rejection.get('row', -1)
                rejections[label] += 1
                examples.setdefault(label, {'order': order, **result})
    return {'orders': orders, 'summary': {'affine' if key else 'linear': dict(value) for key, value in counts.items()},
            'rejections': [{'affine': key[0], 'stage': key[1], 'prime': key[2], 'row': key[3], 'settings': value}
                           for key, value in sorted(rejections.items())],
            'outcome_sha256': digest.hexdigest(), 'survivors': survivors,
            'certificate_examples': list(examples.values()), 'seconds': perf_counter()-started}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--limit', type=int)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run(args.limit)
    print(json.dumps({key: result[key] for key in ('orders', 'summary', 'seconds')}, indent=2))
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
