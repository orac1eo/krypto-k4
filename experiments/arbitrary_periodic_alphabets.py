"""Certify periodic-key feasibility with two arbitrary rank alphabets."""

import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter

from field_factorization import PrimeFactor
from periods import DEFAULT_INPUT, read_cribs

ABC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'


def equations(ciphertext, cribs, period):
    if period < 1:
        raise ValueError('Period must be positive')
    rows = []
    for position, plain in cribs:
        row = [0] * (52 + period)
        row[ABC.index(plain)] = -1
        row[26 + ABC.index(ciphertext[position - 1])] = 1
        row[52 + (position - 1) % period] = -1
        rows.append(row)
    return rows


def collision_certificate(ciphertext, cribs, period):
    rows = equations(ciphertext, cribs, period)
    factors = [PrimeFactor(rows, prime) for prime in (2, 13)]
    for offset, side in ((0, 'plaintext'), (26, 'ciphertext')):
        for a, b in combinations(range(26), 2):
            target = [0] * (52 + period)
            target[offset + a], target[offset + b] = 1, -1
            weights = [factor.weights(target) for factor in factors]
            if all(weight is not None for weight in weights):
                combined = [(v + 13 * ((u - v) % 2)) % 26
                            for u, v in zip(*weights)]
                combined = [v if v < 13 else v - 26 for v in combined]
                certificate = dict(side=side, letters=ABC[a] + ABC[b],
                                   observation_weights=combined)
                verify_certificate(ciphertext, cribs, period, certificate)
                return certificate
    return None


def verify_certificate(ciphertext, cribs, period, certificate):
    rows = equations(ciphertext, cribs, period)
    weights = certificate['observation_weights']
    if len(weights) != len(rows):
        raise ValueError('Certificate has the wrong number of observations')
    a, b = certificate['letters']
    if a == b or certificate['side'] not in ('plaintext', 'ciphertext'):
        raise ValueError('Invalid rank collision')
    offset = 0 if certificate['side'] == 'plaintext' else 26
    target = [0] * (52 + period)
    target[offset + ABC.index(a)], target[offset + ABC.index(b)] = 1, -1
    actual = [sum(w * row[j] for w, row in zip(weights, rows)) % 26
              for j in range(52 + period)]
    if actual != [v % 26 for v in target]:
        raise ValueError('Certificate does not force the claimed collision')
    return True


def complete_alphabet(ranks):
    free = iter(sorted(set(range(26)) - set(ranks.values())))
    completed = {letter: ranks[letter] if letter in ranks else next(free)
                 for letter in ABC}
    return ''.join(sorted(ABC, key=completed.get))


def find_witness(ciphertext, cribs, period, distinct_key=False):
    if period < 1 or (distinct_key and period > 26):
        raise ValueError('Invalid key length for the requested restriction')
    # SAT only constructs witnesses. Their validity does not depend on the solver.
    from pysat.card import CardEnc, EncType
    from pysat.formula import IDPool
    from pysat.solvers import Solver

    names = sorted({('p', x) for _, x in cribs}
                   | {('c', ciphertext[i - 1]) for i, _ in cribs}
                   | {('k', (i - 1) % period) for i, _ in cribs})
    pool, clauses = IDPool(), []
    variables = {name: [pool.id((name, v)) for v in range(26)] for name in names}
    for values in variables.values():
        clauses.extend(CardEnc.equals(values, 1, vpool=pool,
                                      encoding=EncType.seqcounter).clauses)
    for kind in ('p', 'c', 'k') if distinct_key else ('p', 'c'):
        for value in range(26):
            clauses.extend(CardEnc.atmost([variables[n][value] for n in names if n[0] == kind],
                                          1, vpool=pool, encoding=EncType.seqcounter).clauses)
    # Independent rank translations can set one observed symbol per alphabet to zero.
    for kind in ('p', 'c'):
        clauses.append([variables[next(n for n in names if n[0] == kind)][0]])
    for position, plain in cribs:
        a = variables['p', plain]
        b = variables['c', ciphertext[position - 1]]
        key = variables['k', (position - 1) % period]
        for av in range(26):
            for kv in range(26):
                clauses.append([-a[av], -key[kv], b[(av + kv) % 26]])
    with Solver(name='cadical195', bootstrap_with=clauses) as solver:
        if not solver.solve():
            raise ValueError('No witness; a solver result alone is not an exclusion certificate')
        model = set(solver.get_model())
    ranks = {name: next(v for v, literal in enumerate(values) if literal in model)
             for name, values in variables.items()}
    plain = complete_alphabet({n[1]: v for n, v in ranks.items() if n[0] == 'p'})
    cipher = complete_alphabet({n[1]: v for n, v in ranks.items() if n[0] == 'c'})
    observed_key = {n[1]: v for n, v in ranks.items() if n[0] == 'k'}
    unused = iter(sorted(set(range(26)) - set(observed_key.values())))
    key = [observed_key[i] if i in observed_key else (next(unused) if distinct_key else 0)
           for i in range(period)]
    reading = ''.join(plain[(cipher.index(c) - key[i % period]) % 26]
                      for i, c in enumerate(ciphertext))
    result = dict(plain_alphabet=plain, cipher_alphabet=cipher, key=key,
                  reading=reading, distinct_key=distinct_key)
    verify_witness(ciphertext, cribs, period, result)
    return result


def verify_witness(ciphertext, cribs, period, witness):
    plain, cipher, key = (witness[k] for k in ('plain_alphabet', 'cipher_alphabet', 'key'))
    if sorted(plain) != list(ABC) or sorted(cipher) != list(ABC):
        raise ValueError('Ranks are not permutations')
    if len(key) != period or any(type(v) is not int or not 0 <= v < 26 for v in key):
        raise ValueError('Invalid numerical key')
    if witness['distinct_key'] and len(set(key)) != period:
        raise ValueError('Key entries repeat')
    reading = witness['reading']
    if len(reading) != len(ciphertext) or any(reading[i - 1] != c for i, c in cribs):
        raise ValueError('Plaintext observations do not match')
    encoded = ''.join(cipher[(plain.index(c) + key[i % period]) % 26]
                      for i, c in enumerate(reading))
    if encoded != ciphertext:
        raise ValueError('Full re-encryption does not match')
    return True


def run():
    began = perf_counter()
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    records = []
    for period in range(1, 27):
        certificate = collision_certificate(ciphertext, cribs, period)
        records.append(dict(period=period, certificate=certificate,
                            witness=None if certificate else find_witness(ciphertext, cribs, period)))
    return dict(reference_sha256=sha256(DEFAULT_INPUT.read_bytes()).hexdigest(),
                generator_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                model='rank_C(C_i) = rank_P(P_i) + key[(i-1) mod period] mod 26',
                alphabet_scope='two arbitrary permutations of A-Z', records=records,
                feasible_periods=[r['period'] for r in records if r['witness']],
                distinct_period19_witness=find_witness(ciphertext, cribs, 19, True),
                seconds=perf_counter() - began)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
