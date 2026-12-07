"""Capacity certificates for separately routed 2-by-13 alphabet coordinates."""

import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random

from english_model import DATA
from periods import DEFAULT_INPUT, read_cribs
from route_transfer import two_turn_route

AZ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'


def digest(value):
    return sha256(json.dumps(value, separators=(',', ':')).encode('ascii')).hexdigest()


def frozen_routes(length):
    routes = [('identity', list(range(length)))]
    for first, second in ((42, 14), (14, 42)):
        route = two_turn_route(length, first, second)
        routes.extend([(f'{first}-then-{second}', route),
                       (f'{first}-then-{second}-inverse', [route.index(i) for i in range(length)])])
    return routes


def capacity_certificate(ciphertext, cribs, column_route, rows=2):
    """A column has only rows cells, regardless of the row-coordinate route."""
    destination = [0]*len(column_route)
    for output, source in enumerate(column_route):
        destination[source] = output
    by_letter = defaultdict(list)
    for position, letter in cribs:
        output = destination[position-1]
        by_letter[letter].append((position, output+1, ciphertext[output]))
    for letter, observations in by_letter.items():
        for subset in combinations(observations, rows+1):
            if len({symbol for _, _, symbol in subset}) == rows+1:
                return dict(plaintext_letter=letter, column_capacity=rows,
                            observations=[dict(plaintext_position=i, ciphertext_position=j,
                                               ciphertext_letter=c) for i, j, c in subset])
    return None


def encode(text, plain, cipher, row_route, column_route, columns=13):
    ranks = {letter: i for i, letter in enumerate(plain)}
    return ''.join(cipher[columns*(ranks[text[r]]//columns)+ranks[text[s]]%columns]
                   for r, s in zip(row_route, column_route))


def decode(text, plain, cipher, row_route, column_route, columns=13):
    row_values, column_values = [None]*len(text), [None]*len(text)
    for j, letter in enumerate(text):
        rank = cipher.index(letter)
        row_values[row_route[j]] = rank//columns
        column_values[column_route[j]] = rank%columns
    return ''.join(plain[columns*r+c] for r, c in zip(row_values, column_values))


def verify_certificate(certificate, ciphertext, cribs, route):
    """Verify literals directly without using the certificate search."""
    observations = certificate['observations']
    assert certificate['column_capacity'] == 2 and len(observations) == 3
    assert len({row['ciphertext_letter'] for row in observations}) == 3
    assert len({row['plaintext_position'] for row in observations}) == 3
    for row in observations:
        i, j = row['plaintext_position']-1, row['ciphertext_position']-1
        assert (i+1, certificate['plaintext_letter']) in cribs
        assert route[j] == i and ciphertext[j] == row['ciphertext_letter']


def controls(routes, positions):
    truth = json.loads((DATA/'k3.json').read_text())['plaintext'][:97]
    results = []
    for a, (row_name, row_route) in enumerate(routes):
        for b, (column_name, column_route) in enumerate(routes):
            if a == b:
                continue
            seed = 76000+5*a+b
            rng = Random(seed)
            plain, cipher = [''.join(rng.sample(AZ, 26)) for _ in range(2)]
            # Literal split, separate list permutations, and cell lookup.
            addresses = [divmod(plain.index(letter), 13) for letter in truth]
            first = [addresses[i][0] for i in row_route]
            second = [addresses[i][1] for i in column_route]
            ciphertext = ''.join(cipher[13*r+c] for r, c in zip(first, second))
            cribs = [(i, truth[i-1]) for i in positions]
            assert capacity_certificate(ciphertext, cribs, column_route) is None
            assert decode(ciphertext, plain, cipher, row_route, column_route) == truth
            assert encode(truth, plain, cipher, row_route, column_route) == ciphertext
            results.append(dict(row_route=row_name, column_route=column_name, seed=seed,
                                plain_alphabet=plain, cipher_alphabet=cipher,
                                ciphertext=ciphertext, cribs=cribs, recovered=truth))
    return results


def run():
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    routes = frozen_routes(len(ciphertext))
    assert len({tuple(route) for _, route in routes}) == 5
    records = []
    for name, route in routes:
        assert sorted(route) == list(range(97))
        certificate = capacity_certificate(ciphertext, cribs, route)
        if certificate is None:
            raise AssertionError('The frozen capacity argument did not decide every route')
        verify_certificate(certificate, ciphertext, cribs, route)
        records.append(dict(name=name, source_at_output=route,
                            mapping_sha256=digest(route), certificate=certificate))
    return dict(model='B(C[j]) = (row(A(P[R[j]])), column(A(P[S[j]])))',
                alphabet_shape=[2, 13], frozen_route_count=5, labelled_route_pairs=25,
                excluded_column_routes=5, row_route_scope='every permutation of 97 positions',
                sat_calls=0, language_scores=0, routes=records,
                controls=controls(routes, [i for i, _ in cribs]),
                reference_sha256=sha256(DEFAULT_INPUT.read_bytes()).hexdigest(),
                k3_sha256=sha256((DATA/'k3.json').read_bytes()).hexdigest(),
                source_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                route_source_sha256=sha256(Path(__file__).with_name('route_transfer.py').read_bytes()).hexdigest(),
                column_source_sha256=sha256(Path(__file__).with_name('k3.py').read_bytes()).hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ('routes', 'controls')}, indent=2))
