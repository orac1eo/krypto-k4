"""Fit sums of independent periodic keys and compute exact conditional predictions."""

from collections import Counter
from itertools import combinations
import json
import math

from hill_cribs import solve
from material_clue import CONVENTIONS
from periods import DEFAULT_INPUT, read_cribs


PRIMARY = (4, 5, 6, 7)


def design(periods, positions):
    rows = []
    for position in positions:
        row = []
        for period in periods:
            row.extend(int(j == (position-1) % period) for j in range(period))
        rows.append(row)
    return rows


def fit(rows, values, prime):
    return solve([row + [value] for row, value in zip(rows, values)], len(rows[0]), prime)


def dual_weights(rows, target, prime):
    """Express a predicted shift as a combination of observed shifts, if possible."""
    equations = [[row[j] for row in rows] + [value] for j, value in enumerate(target)]
    result = solve(equations, len(rows), prime)
    return None if result is None else result[1]


def predicted_letters(ciphertext, position, convention, values, weights):
    plain, cipher, sign = convention
    residues = []
    for prime, coefficients in zip((2, 13), weights):
        residues.append(None if coefficients is None else sum(a*b for a, b in zip(coefficients, values)) % prime)
    shifts = [value for value in range(26) if all(r is None or value % p == r for p, r in zip((2, 13), residues))]
    return ''.join(sorted(plain[sign * (value-cipher.index(ciphertext[position-1])) % 26] for value in shifts))


def evaluate(ciphertext, cribs, periods):
    variables = sum(periods)
    first = [(i, p) for i, p in cribs if i < 40]
    second = [(i, p) for i, p in cribs if i >= 40]
    whole = design(periods, range(1, len(ciphertext)+1))
    rows = design(periods, [i for i, _ in cribs])
    train = design(periods, [i for i, _ in first])
    checks = design(periods, [i for i, _ in second])
    global_ranks = [fit(whole, [0]*len(whole), p)[0] for p in (2, 13)]
    crib_ranks = [fit(rows, [0]*len(rows), p)[0] for p in (2, 13)]
    weights = [[dual_weights(train, row, p) for p in (2, 13)] for row in checks]
    outcomes = []
    for index, convention in enumerate(CONVENTIONS):
        plain, cipher, sign = convention
        values = [(cipher.index(ciphertext[i-1]) + sign*plain.index(p)) % 26 for i, p in cribs]
        train_values = [(cipher.index(ciphertext[i-1]) + sign*plain.index(p)) % 26 for i, p in first]
        trained = all(fit(train, train_values, p) is not None for p in (2, 13))
        joint = all(fit(rows, values, p) is not None for p in (2, 13))
        outcome = {'convention': index, 'training_fits': trained, 'joint_fits': joint}
        if trained:
            domains = [predicted_letters(ciphertext, i, convention, train_values, weight)
                       for (i, _), weight in zip(second, weights)]
            outcome.update(holdout_domains=domains,
                           excluded_holdout_positions=[i for (i, p), letters in zip(second, domains) if p not in letters])
        outcomes.append(outcome)
    return {'periods': periods, 'raw_key_values': variables, 'global_ranks': global_ranks,
            'crib_ranks': crib_ranks, 'free_keystream_dimensions': [a-b for a, b in zip(global_ranks, crib_ranks)],
            'outcomes': outcomes}


def forced_mask(ciphertext, cribs, periods, convention):
    plain, cipher, sign = convention
    rows = design(periods, [i for i, _ in cribs])
    values = [(cipher.index(ciphertext[i-1])+sign*plain.index(p)) % 26 for i, p in cribs]
    if not all(fit(rows, values, prime) is not None for prime in (2, 13)):
        raise ValueError('No joint key exists')
    domains = [predicted_letters(ciphertext, i, convention, values,
                                [dual_weights(rows, row, p) for p in (2, 13)])
               for i, row in enumerate(design(periods, range(1, len(ciphertext)+1)), 1)]
    return ''.join(letters if len(letters) == 1 else '?' for letters in domains), [len(letters) for letters in domains]


def main():
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    families = [('primary', [PRIMARY]), ('pairs', list(combinations(range(2, 27), 2))),
                ('triples', list(combinations(range(2, 14), 3)))]
    all_results, summaries = [], {}
    for name, periods_list in families:
        counts = Counter()
        dimensions = Counter()
        results = []
        for periods in periods_list:
            result = evaluate(ciphertext, cribs, periods)
            result['family'] = name
            results.append(result)
            outcomes = result['outcomes']
            counts['period_sets'] += 1
            counts['period_sets_with_joint_fit'] += any(row['joint_fits'] for row in outcomes)
            for row in outcomes:
                counts['conventions'] += 1
                counts['training_fits'] += row['training_fits']
                counts['joint_fits'] += row['joint_fits']
                if row['joint_fits']:
                    dimensions[(*result['global_ranks'], *result['free_keystream_dimensions'])] += 1
                if row['training_fits']:
                    counts['individual_holdout_conflicts'] += bool(row['excluded_holdout_positions'])
                    counts['joint_only_holdout_conflicts'] += not row['joint_fits'] and not row['excluded_holdout_positions']
        summaries[name] = {**counts, 'dimension_counts': [list(key)+[value] for key, value in sorted(dimensions.items())]}
        all_results.extend(results)
        print(name, dict(counts), flush=True)
    feasible = [r for r in all_results if any(o['joint_fits'] for o in r['outcomes'])]
    sizes = [2**r['global_ranks'][0] * 13**r['global_ranks'][1] for r in feasible]
    minimum = min(sizes)
    minimal = [r for r, size in zip(feasible, sizes) if size == minimum]
    for row in minimal:
        for outcome in row['outcomes']:
            if outcome['joint_fits']:
                mask, domain_sizes = forced_mask(ciphertext, cribs, row['periods'], CONVENTIONS[outcome['convention']])
                outcome.update(forced_mask=mask, domain_sizes=domain_sizes)
                if '?' not in mask:
                    plain, cipher, sign = CONVENTIONS[outcome['convention']]
                    values = [(cipher.index(ciphertext[i-1])+sign*plain.index(p)) % 26 for i, p in cribs]
                    rows = design(row['periods'], [i for i, _ in cribs])
                    x, y = [fit(rows, values, prime)[1] for prime in (2, 13)]
                    key = [(v+13*((u-v) % 2)) % 26 for u, v in zip(x, y)]
                    shifts = [sum(a*b for a, b in zip(r, key)) % 26 for r in design(row['periods'], range(1, len(mask)+1))]
                    encrypted = ''.join(cipher[(k-sign*plain.index(p)) % 26] for p, k in zip(mask, shifts))
                    if encrypted != ciphertext:
                        raise AssertionError('Fully forced reading fails re-encryption')
                    outcome['key_values'] = key
    report = {'summary': summaries, 'primary': all_results[0], 'minimum_model_size': minimum, 'minimum_model_bits': math.log2(minimum),
              'minimal_feasible': minimal}
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
