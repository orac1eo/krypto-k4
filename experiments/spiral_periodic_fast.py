"""Factorized Stage40 runner; retain the original analyzer as a reference."""

import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
import platform
from pathlib import Path
from time import perf_counter

from field_factorization import PrimeFactor
from material_clue import CONVENTIONS
from periodic_key_sums import PRIMARY, design
from periods import DEFAULT_INPUT, read_cribs
from spiral_periodic_keys import analyze as reference, routes
from worksheet_phased_wheels import observations


@lru_cache(maxsize=4096)
def geometry(clocks, periods):
    matrix = design(periods, [i + 1 for i in clocks])
    whole = [PrimeFactor(matrix, p) for p in (2, 13)]
    train = [PrimeFactor(matrix[:13], p) for p in (2, 13)]
    weights = [[factor.weights(row) for factor in train] for row in matrix[13:]]
    return whole, train, weights


def analyze(rows, periods):
    if len(periods) == 1:
        return reference(rows, periods)
    whole, train, weights = geometry(tuple(i for i, _, _ in rows), tuple(periods))
    output = []
    for index, (plain, cipher, sign) in enumerate(CONVENTIONS):
        val = [(cipher.index(c) + sign * plain.index(p)) % 26 for _, p, c in rows]
        trained = all(factor.consistent(val[:13]) for factor in train)
        joint = all(factor.consistent(val) for factor in whole)
        excluded = trained and any(w is not None and sum(a*b for a, b in zip(w, val[:13])) % p != v % p
                                  for pair, v in zip(weights, val[13:]) for p, w in zip((2, 13), pair))
        ranks = [factor.rank for factor in whole]
        output.append(dict(convention=index, training=trained, joint=joint, marginal_conflict=excluded,
                           predicted_letters=sum(all(w is not None for w in pair) for pair in weights) if trained else 0,
                           constrained_prime_coordinates=sum(w is not None for pair in weights for w in pair) if trained else 0,
                           crib_ranks=ranks, training_ranks=[factor.rank for factor in train],
                           residual_dimensions=[18-r for r in ranks]))
    return output


def benchmark(ciphertext, cribs, catalogue):
    # Fixed evenly spaced sample, chosen before timing or examining results.
    selected = [list(catalogue)[i*(len(catalogue)-1)//31] for i in range(32)]
    rows = [observations(ciphertext, cribs, route, order) for route in selected
            for order in ('shift-first', 'route-first')]
    results, timings = [], []
    for function in (reference, analyze):
        geometry.cache_clear()
        start = perf_counter()
        results.append([function(row, PRIMARY) for row in rows])
        timings.append(perf_counter()-start)
    if results[0] != results[1]:
        raise AssertionError('Sample outcomes differ')
    return dict(route_sample=32, layered_outcomes=512, reference_seconds=timings[0],
                factorized_seconds=timings[1], speedup=timings[0]/timings[1])


def scan(ciphertext, cribs, catalogue, compare_reference=False):
    summary = {name: Counter() for name in ('single', 'layered')}
    survivors = []
    digest = sha256()
    reference_digest = sha256() if compare_reference else None
    for route, label in catalogue.items():
        for order in ('shift-first', 'route-first'):
            rows = observations(ciphertext, cribs, route, order)
            for periods in [(q,) for q in range(1, 27)] + [PRIMARY]:
                family = 'single' if len(periods) == 1 else 'layered'
                counts = summary[family]
                outcomes = analyze(rows, periods)
                encoded = json.dumps(outcomes, sort_keys=True, separators=(',', ':')).encode()+b'\n'
                digest.update(encoded)
                if compare_reference:
                    expected = reference(rows, periods)
                    if outcomes != expected:
                        raise AssertionError((label, order, periods, outcomes, expected))
                    reference_digest.update(json.dumps(expected, sort_keys=True, separators=(',', ':')).encode()+b'\n')
                for outcome in outcomes:
                    counts['settings'] += 1
                    counts['training_fits'] += outcome['training']
                    counts['joint_fits'] += outcome['joint']
                    if outcome['training']:
                        counts['trained_with_marginal_prediction'] += outcome['constrained_prime_coordinates'] > 0
                        counts['marginal_conflicts'] += outcome['marginal_conflict']
                        counts['joint_only_conflicts'] += not outcome['joint'] and not outcome['marginal_conflict']
                    if outcome['joint']:
                        counts['saturated_joint_fits'] += outcome['crib_ranks'] == [24, 24]
                        counts['joint_with_marginal_prediction'] += outcome['constrained_prime_coordinates'] > 0
                        survivors.append(dict(route=label, order=order, periods=periods, **outcome))
    report = dict(routes=len(catalogue), summary=summary, survivors=survivors)
    return report, digest.hexdigest(), reference_digest.hexdigest() if reference_digest else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--compare-reference', action='store_true', help='Compare every field of every outcome against the original analyzer')
    parser.add_argument('--output', type=Path, help='Verification record path; defaults to data/spiral-periodic-performance.json')
    args = parser.parse_args()
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    catalogue = routes(len(ciphertext))
    timing = benchmark(ciphertext, cribs, catalogue)
    print(json.dumps(timing), flush=True)
    geometry.cache_clear()
    start = perf_counter()
    report, digest, reference_digest = scan(ciphertext, cribs, catalogue, args.compare_reference)
    elapsed = perf_counter()-start
    saved = json.loads((Path(__file__).resolve().parents[1]/'data/spiral-periodic-keys.json').read_text())
    if json.loads(json.dumps(report)) != saved:
        raise AssertionError('Full summary or survivor records differ from Stage40')
    verification = dict(benchmark=timing, scan_seconds=elapsed, compare_reference=args.compare_reference,
                        all_outcomes_sha256=digest, reference_outcomes_sha256=reference_digest,
                        saved_summary_and_survivors_equal=True, settings=1011312,
                        environment=dict(python=platform.python_version(), system=platform.system(),
                                         release=platform.release(), machine=platform.machine()))
    path = args.output or Path(__file__).resolve().parents[1]/'data/spiral-periodic-performance.json'
    path.write_text(json.dumps(verification, indent=2)+'\n')
    print(json.dumps(verification, indent=2))


if __name__ == '__main__':
    main()
