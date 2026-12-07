"""Classify progressive periodic keys under two arbitrary rank alphabets."""

import argparse
from hashlib import sha256
from itertools import combinations
import json
from math import gcd
from pathlib import Path
from time import perf_counter

from arbitrary_periodic_alphabets import ABC, complete_alphabet, equations
from field_factorization import PrimeFactor
from periods import DEFAULT_INPUT, read_cribs

REPRESENTATIVES = (0, 1, 2, 13)
UNITS = tuple(u for u in range(26) if gcd(u, 26) == 1)


def orbit(drift):
    if type(drift) is not int or not 0 <= drift < 26:
        raise ValueError('Drift must be a residue modulo 26')
    representative = {26: 0, 1: 1, 2: 2, 13: 13}[gcd(drift, 26)]
    multiplier = next(u for u in UNITS if u * representative % 26 == drift)
    return representative, multiplier


def precompute(ciphertext, cribs, period):
    rows = equations(ciphertext, cribs, period)
    factors = [PrimeFactor(rows, q) for q in (2, 13)]
    collisions = []
    for offset, side in ((0, 'plaintext'), (26, 'ciphertext')):
        for a, b in combinations(range(26), 2):
            target = [0] * (52 + period)
            target[offset + a], target[offset + b] = 1, -1
            weights = [factor.weights(target) for factor in factors]
            if all(w is not None for w in weights):
                combined = [(v + 13 * ((u - v) % 2)) % 26 for u, v in zip(*weights)]
                collisions.append(dict(kind='rank_collision', side=side, letters=ABC[a] + ABC[b],
                                       modulus=26, observation_weights=combined))
    return factors, collisions


def exclusion(ciphertext, cribs, period, drift, prepared=None):
    factors, collisions = prepared if prepared is not None else precompute(ciphertext, cribs, period)
    rhs = [drift * ((i - 1) // period) for i, _ in cribs]
    for factor in factors:
        for weights in factor.transform[factor.rank:]:
            if sum(w * value for w, value in zip(weights, rhs)) % factor.prime:
                certificate = dict(kind='inconsistent_equations', modulus=factor.prime,
                                   observation_weights=list(weights))
                verify_certificate(ciphertext, cribs, period, drift, certificate)
                return certificate
    for certificate in collisions:
        if sum(w * value for w, value in zip(certificate['observation_weights'], rhs)) % 26 == 0:
            verify_certificate(ciphertext, cribs, period, drift, certificate)
            return certificate
    return None


def verify_certificate(ciphertext, cribs, period, drift, certificate):
    rows = equations(ciphertext, cribs, period)
    weights, modulus = certificate['observation_weights'], certificate['modulus']
    if len(weights) != len(rows) or modulus not in (2, 13, 26):
        raise ValueError('Invalid certificate dimensions or modulus')
    actual = [sum(w * row[j] for w, row in zip(weights, rows)) % modulus
              for j in range(52 + period)]
    rhs = sum(w * drift * ((i - 1) // period) for w, (i, _) in zip(weights, cribs)) % modulus
    if certificate['kind'] == 'inconsistent_equations':
        if any(actual) or rhs == 0:
            raise ValueError('Certificate does not contradict the equations')
    elif certificate['kind'] == 'rank_collision':
        a, b = certificate['letters']
        if a == b or certificate['side'] not in ('plaintext', 'ciphertext') or modulus != 26:
            raise ValueError('Invalid rank collision')
        offset = 0 if certificate['side'] == 'plaintext' else 26
        target = [0] * (52 + period)
        target[offset + ABC.index(a)], target[offset + ABC.index(b)] = 1, -1
        if actual != [v % 26 for v in target] or rhs != 0:
            raise ValueError('Certificate does not force a full rank collision')
    else:
        raise ValueError('Unknown certificate kind')
    return True


def verify_witness(ciphertext, cribs, period, drift, witness):
    plain, cipher, key, reading = (witness[k] for k in ('plain_alphabet', 'cipher_alphabet', 'key', 'reading'))
    if sorted(plain) != list(ABC) or sorted(cipher) != list(ABC):
        raise ValueError('Ranks are not permutations')
    if len(key) != period or any(type(k) is not int or not 0 <= k < 26 for k in key):
        raise ValueError('Invalid primer')
    if len(reading) != len(ciphertext) or any(reading[i - 1] != x for i, x in cribs):
        raise ValueError('Known plaintext mismatch')
    encoded = ''.join(cipher[(plain.index(x) + key[i % period] + drift * (i // period)) % 26]
                      for i, x in enumerate(reading))
    if encoded != ciphertext:
        raise ValueError('Full re-encryption mismatch')
    return True


def find_witness(ciphertext, cribs, period, drift):
    from pysat.card import CardEnc, EncType
    from pysat.formula import IDPool
    from pysat.solvers import Solver

    names = sorted({('p', x) for _, x in cribs}
                   | {('c', ciphertext[i - 1]) for i, _ in cribs}
                   | {('k', (i - 1) % period) for i, _ in cribs})
    pool, clauses = IDPool(), []
    variables = {n: [pool.id((n, v)) for v in range(26)] for n in names}
    for values in variables.values():
        clauses.extend(CardEnc.equals(values, 1, vpool=pool, encoding=EncType.seqcounter).clauses)
    for kind in ('p', 'c'):
        for value in range(26):
            clauses.extend(CardEnc.atmost([variables[n][value] for n in names if n[0] == kind],
                                          1, vpool=pool, encoding=EncType.seqcounter).clauses)
        clauses.append([variables[next(n for n in names if n[0] == kind)][0]])
    for i, plain in cribs:
        a, b, key = variables['p', plain], variables['c', ciphertext[i - 1]], variables['k', (i - 1) % period]
        advance = drift * ((i - 1) // period)
        for av in range(26):
            for kv in range(26):
                clauses.append([-a[av], -key[kv], b[(av + kv + advance) % 26]])
    with Solver(name='cadical195', bootstrap_with=clauses) as solver:
        solver.conf_budget(10000)
        status = solver.solve_limited()
        if status is not True:
            return None, 'conflict_budget' if status is None else 'negative_solver_result_without_certificate'
        model = set(solver.get_model())
    ranks = {n: next(v for v, literal in enumerate(values) if literal in model)
             for n, values in variables.items()}
    plain = complete_alphabet({n[1]: v for n, v in ranks.items() if n[0] == 'p'})
    cipher = complete_alphabet({n[1]: v for n, v in ranks.items() if n[0] == 'c'})
    key = [ranks.get(('k', i), 0) for i in range(period)]
    reading = ''.join(plain[(cipher.index(x) - key[i % period] - drift * (i // period)) % 26]
                      for i, x in enumerate(ciphertext))
    witness = dict(plain_alphabet=plain, cipher_alphabet=cipher, key=key, reading=reading)
    verify_witness(ciphertext, cribs, period, drift, witness)
    return witness, None


def scale_witness(witness, multiplier):
    if multiplier not in UNITS:
        raise ValueError('Rank multiplier must be a unit modulo 26')
    def scaled(alphabet):
        output = [''] * 26
        for rank, letter in enumerate(alphabet):
            output[multiplier * rank % 26] = letter
        return ''.join(output)
    return dict(plain_alphabet=scaled(witness['plain_alphabet']),
                cipher_alphabet=scaled(witness['cipher_alphabet']),
                key=[multiplier * k % 26 for k in witness['key']], reading=witness['reading'])


def run():
    began = perf_counter()
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    canonical, records = [], []
    for period in range(1, 27):
        prepared = precompute(ciphertext, cribs, period)
        by_drift = {}
        for drift in REPRESENTATIVES:
            certificate = exclusion(ciphertext, cribs, period, drift, prepared)
            witness, unresolved = (None, None) if certificate else find_witness(ciphertext, cribs, period, drift)
            row = dict(period=period, drift=drift, certificate=certificate, witness=witness,
                       unresolved=unresolved, status='excluded' if certificate else 'feasible' if witness else 'unresolved')
            canonical.append(row)
            by_drift[drift] = row
        for drift in range(26):
            representative, multiplier = orbit(drift)
            source = by_drift[representative]
            certificate = source['certificate']
            witness = scale_witness(source['witness'], multiplier) if source['witness'] else None
            if certificate:
                verify_certificate(ciphertext, cribs, period, drift, certificate)
            if witness:
                verify_witness(ciphertext, cribs, period, drift, witness)
            records.append(dict(period=period, drift=drift, representative=representative,
                                unit_multiplier=multiplier, status=source['status'],
                                certificate=certificate, witness=witness, unresolved=source['unresolved']))
    counts = {status: sum(r['status'] == status for r in records) for status in ('feasible', 'excluded', 'unresolved')}
    feasible_lengths = sorted({r['period'] for r in records if r['status'] == 'feasible'})
    minimum = min(feasible_lengths) if feasible_lengths else None
    minimum_proved = minimum is not None and all(r['status'] == 'excluded' for r in records if r['period'] < minimum)
    return dict(reference_sha256=sha256(DEFAULT_INPUT.read_bytes()).hexdigest(),
                generator_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                equation='rank_C(C_i)-rank_P(P_i)=key[(i-1) mod p]+d*floor((i-1)/p) mod26',
                arbitrary_rank_alphabets=True, solver_conflict_budget_per_case=10000,
                canonical_count=len(canonical), labelled_count=len(records), counts=counts,
                complete_classification=counts['unresolved'] == 0,
                minimum_primer_length=minimum, minimum_proved=minimum_proved,
                feasible_lengths=feasible_lengths, canonical=canonical, records=records,
                seconds=perf_counter() - began)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ('canonical', 'records')}, indent=2))
