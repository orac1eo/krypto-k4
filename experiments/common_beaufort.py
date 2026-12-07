"""Classify common-alphabet Beaufort keys and optimize the frozen catalogue."""

import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter

from arbitrary_periodic_alphabets import ABC, complete_alphabet
from field_factorization import PrimeFactor
from fourgram_model import score
from period24_keyword_completion import run_jobs
from period26_bound import CENSUS, source_data
from periodic_keyword_alphabets import recover
from periods import DEFAULT_INPUT, read_cribs


def rows_for(ciphertext, cribs, period):
    rows = []
    for position, plain in cribs:
        row = [0] * (26 + period)
        row[ABC.index(plain)] += 1
        row[ABC.index(ciphertext[position - 1])] += 1
        row[26 + (position - 1) % period] -= 1
        rows.append(row)
    return rows


def collision(ciphertext, cribs, period):
    rows = rows_for(ciphertext, cribs, period)
    factors = [PrimeFactor(rows, prime) for prime in (2, 13)]
    for a, b in combinations(range(26), 2):
        target = [0] * (26 + period)
        target[a], target[b] = 1, -1
        weights = [factor.weights(target) for factor in factors]
        if all(w is not None for w in weights):
            combined = [(v + 13 * ((u - v) % 2)) % 26 for u, v in zip(*weights)]
            result = dict(letters=ABC[a] + ABC[b],
                          observation_weights=[w if w < 13 else w - 26 for w in combined])
            verify_certificate(ciphertext, cribs, period, result)
            return result
    return None


def verify_certificate(ciphertext, cribs, period, certificate):
    rows = rows_for(ciphertext, cribs, period)
    weights = certificate['observation_weights']
    a, b = certificate['letters']
    if len(weights) != len(rows) or a == b:
        raise ValueError('Invalid rank-collision certificate')
    target = [0] * (26 + period)
    target[ABC.index(a)], target[ABC.index(b)] = 1, -1
    actual = [sum(w * row[j] for w, row in zip(weights, rows)) % 26
              for j in range(26 + period)]
    if actual != [v % 26 for v in target]:
        raise ValueError('Certificate does not force the claimed collision')
    return True


def verify_witness(ciphertext, cribs, period, witness):
    alphabet, key, reading = (witness[k] for k in ('alphabet', 'key', 'reading'))
    if sorted(alphabet) != list(ABC) or len(key) != period:
        raise ValueError('Invalid alphabet or key length')
    if any(type(v) is not int or not 0 <= v < 26 for v in key):
        raise ValueError('Invalid key value')
    if len(reading) != len(ciphertext) or any(reading[i - 1] != x for i, x in cribs):
        raise ValueError('Known plaintext mismatch')
    encoded = ''.join(alphabet[(key[i % period] - alphabet.index(x)) % 26]
                      for i, x in enumerate(reading))
    if encoded != ciphertext:
        raise ValueError('Re-encryption mismatch')
    return True


def find_witness(ciphertext, cribs, period):
    from pysat.card import CardEnc, EncType
    from pysat.formula import IDPool
    from pysat.solvers import Solver

    names = sorted({('a', x) for _, x in cribs}
                   | {('a', ciphertext[i - 1]) for i, _ in cribs}
                   | {('k', (i - 1) % period) for i, _ in cribs})
    pool, clauses = IDPool(), []
    variables = {n: [pool.id((n, v)) for v in range(26)] for n in names}
    for values in variables.values():
        clauses.extend(CardEnc.equals(values, 1, vpool=pool, encoding=EncType.seqcounter).clauses)
    for value in range(26):
        clauses.extend(CardEnc.atmost([variables[n][value] for n in names if n[0] == 'a'],
                                      1, vpool=pool, encoding=EncType.seqcounter).clauses)
    clauses.append([variables[next(n for n in names if n[0] == 'a')][0]])
    for i, plain in cribs:
        a, b, key = variables['a', plain], variables['a', ciphertext[i - 1]], variables['k', (i - 1) % period]
        for av in range(26):
            for kv in range(26):
                clauses.append([-a[av], -key[kv], b[(kv - av) % 26]])
    with Solver(name='cadical195', bootstrap_with=clauses) as solver:
        solver.conf_budget(10000)
        if solver.solve_limited() is not True:
            raise ValueError('Witness construction failed within the fixed conflict budget')
        model = set(solver.get_model())
    ranks = {n: next(v for v, literal in enumerate(values) if literal in model)
             for n, values in variables.items()}
    alphabet = complete_alphabet({n[1]: v for n, v in ranks.items() if n[0] == 'a'})
    key = [ranks.get(('k', i), 0) for i in range(period)]
    reading = ''.join(alphabet[(key[i % period] - alphabet.index(x)) % 26]
                      for i, x in enumerate(ciphertext))
    result = dict(alphabet=alphabet, key=key, reading=reading)
    verify_witness(ciphertext, cribs, period, result)
    return result


def mask_for(ciphertext, cribs, alphabet, period):
    key = [None] * period
    for i, plain in cribs:
        value = (alphabet.index(plain) + alphabet.index(ciphertext[i - 1])) % 26
        phase = (i - 1) % period
        if key[phase] is not None and key[phase] != value:
            return None
        key[phase] = value
    return key


def run():
    began = perf_counter()
    ciphertext, cribs, alphabets, _, entries = source_data()
    classification = []
    for period in range(1, 27):
        certificate = collision(ciphertext, cribs, period)
        classification.append(dict(period=period, certificate=certificate,
                                   witness=None if certificate else find_witness(ciphertext, cribs, period)))
    feasible = [r['period'] for r in classification if r['witness']]
    if feasible != [23, 26]:
        raise AssertionError('Unexpected feasibility boundary')
    candidates, jobs, counts = [], [], {}
    for period in feasible:
        count = 0
        for index, alphabet in enumerate(alphabets):
            mask = mask_for(ciphertext, cribs, alphabet, period)
            if mask is None:
                continue
            count += 1
            additive = recover(ciphertext, cribs, alphabet, alphabet[::-1], period)['key_mask']
            if additive != [None if k is None else 25 - k for k in mask]:
                raise AssertionError('Beaufort-to-additive conversion mismatch')
            candidates.append(dict(period=period, alphabet_id=index, alphabet=alphabet,
                                   recipe=entries[alphabet], free_phases=[i for i, k in enumerate(mask) if k is None]))
            jobs.append(dict(ciphertext=ciphertext, cribs=cribs, plain_alphabet=alphabet,
                             cipher_alphabet=alphabet[::-1], key_mask=additive))
        counts[str(period)] = count
    if counts != {'23': 0, '26': 1270}:
        raise AssertionError('Unexpected catalogue counts')
    optima, native_seconds = run_jobs(jobs)
    records = []
    for parent, optimum in zip(candidates, optima):
        row = dict(parent, **optimum)
        row['additive_key'] = row['key']
        row['key'] = [25 - k for k in row['additive_key']]
        verify_witness(ciphertext, cribs, parent['period'], row)
        if score(row['reading'], {i - 1 for i, _ in cribs}) != row['score']:
            raise AssertionError('Literal Beaufort score mismatch')
        records.append(row)
    best = min(records, key=lambda r: (-r['score'], r['alphabet_id'], r['assignment_index']))
    return dict(reference_sha256=sha256(DEFAULT_INPUT.read_bytes()).hexdigest(),
                generator_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                census_sha256=sha256(CENSUS.read_bytes()).hexdigest(),
                exact_engine_sha256=sha256(Path(__file__).with_name('period24_complete.cpp').read_bytes()).hexdigest(),
                catalogue_sha256=sha256(('\n'.join(alphabets) + '\n').encode('ascii')).hexdigest(),
                model_counts_sha256=sha256((CENSUS.parent / 'english-fourgrams.txt').read_bytes()).hexdigest(),
                model='rank(P_i) + rank(C_i) = key[(i-1) mod period] mod 26',
                classification=classification, feasible_lengths=feasible, catalogue_counts=counts,
                implicit_completions=sum(26 ** len(r['free_phases']) for r in records),
                best=best, records=records, native_seconds=native_seconds, seconds=perf_counter() - began)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'records'}, indent=2))
