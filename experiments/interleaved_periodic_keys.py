"""Test two periodic substitutions separated by three specified transpositions."""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path

from material_clue import CONVENTIONS
from periodic_key_sums import dual_weights, fit
from periodic_word_keys import kernel_basis
from periods import DEFAULT_INPUT, read_cribs
from route_transfer import two_turn_route
from spiral_periodic_keys import spiral


PERIODS = (4, 5, 6, 7)


def routes(length):
    return {'42-14': tuple(two_turn_route(length, 42, 14)),
            '14-42': tuple(two_turn_route(length, 14, 42)),
            'spiral-12': spiral(length, 12, 1, True)}


def design(route, periods):
    first, second = periods
    return [[int(k == source % first) for k in range(first)] +
            [int(k == output % second) for k in range(second)]
            for output, source in enumerate(route)]


def contradiction(rows, values, prime):
    transpose = list(map(list, zip(*rows)))
    for weights in kernel_basis(transpose, len(rows), prime):
        residue = sum(a*b for a, b in zip(weights, values)) % prime
        if residue:
            return {'prime': prime, 'weights': weights, 'nonzero_residue': residue}
    return None


def domains(ciphertext, outputs, cipher_alphabet, plain_alphabet, sign, rows, values, targets):
    result = []
    for output, target in zip(outputs, targets):
        weights = [dual_weights(rows, target, prime) for prime in (2, 13)]
        residues = [None if w is None else sum(a*b for a, b in zip(w, values)) % prime
                    for w, prime in zip(weights, (2, 13))]
        result.append(''.join(sorted(plain_alphabet[sign*(k-cipher_alphabet.index(ciphertext[output])) % 26]
                                    for k in range(26)
                                    if all(r is None or k % prime == r for r, prime in zip(residues, (2, 13))))))
    return result


def analyze(ciphertext, cribs, route, periods):
    if sorted(route) != list(range(len(ciphertext))):
        raise ValueError('Route must permute every ciphertext position')
    cribs = sorted(cribs)
    inverse = [0]*len(route)
    for output, source in enumerate(route):
        inverse[source] = output
    full = design(route, periods)
    outputs = [inverse[i-1] for i, _ in cribs]
    observed = [full[j] for j in outputs]
    training_indices = [j for j, (i, _) in enumerate(cribs) if i < 40]
    holdout_indices = [j for j, (i, _) in enumerate(cribs) if i >= 40]
    train = [observed[j] for j in training_indices]
    holdout = [observed[j] for j in holdout_indices]
    rank = lambda rows: [fit(rows, [0]*len(rows), p)[0] for p in (2, 13)]
    ranks = {'full_ranks': rank(full), 'training_ranks': rank(train), 'crib_ranks': rank(observed)}
    outcomes = []
    for convention, (plain, cipher, sign) in enumerate(CONVENTIONS):
        values = [(cipher.index(ciphertext[j])+sign*plain.index(p)) % 26 for j, (_, p) in zip(outputs, cribs)]
        training_values = [values[j] for j in training_indices]
        trained = all(fit(train, training_values, p) is not None for p in (2, 13))
        solutions = [fit(observed, values, p) for p in (2, 13)]
        joint = all(solution is not None for solution in solutions)
        outcome = {'convention': convention, 'training_fits': trained, 'joint_fits': joint}
        if trained:
            predicted = domains(ciphertext, [outputs[j] for j in holdout_indices], cipher, plain, sign,
                                train, training_values, holdout)
            outcome.update(holdout_domains=predicted,
                           holdout_conflicts=[cribs[j][0] for j, possible in zip(holdout_indices, predicted)
                                              if cribs[j][1] not in possible])
        if joint:
            residual = [a-b for a, b in zip(ranks['full_ranks'], ranks['crib_ranks'])]
            possibilities = 2**residual[0]*13**residual[1]
            mask_domains = domains(ciphertext, inverse, cipher, plain, sign, observed, values,
                                   [full[j] for j in inverse])
            binary, thirteen = [s[1] for s in solutions]
            key = [(v+13*((u-v) % 2)) % 26 for u, v in zip(binary, thirteen)]
            reading = ['']*len(ciphertext)
            shifts = [sum(a*b for a, b in zip(row, key)) % 26 for row in full]
            for j, source in enumerate(route):
                reading[source] = plain[sign*(shifts[j]-cipher.index(ciphertext[j])) % 26]
            reading = ''.join(reading)
            encoded = ''.join(cipher[(k-sign*plain.index(reading[source])) % 26]
                              for k, source in zip(shifts, route))
            if encoded != ciphertext or any(reading[i-1] != p for i, p in cribs):
                raise AssertionError('Particular solution fails re-encryption')
            outcome.update(residual_dimensions=residual, distinct_full_shifts=possibilities,
                           forced_mask=''.join(d if len(d) == 1 else '?' for d in mask_domains),
                           domain_sizes=[len(d) for d in mask_domains], particular_key=key,
                           particular_reading=reading)
        else:
            certificate_rows = observed if trained else train
            certificate_values = values if trained else training_values
            prime = next(p for p in (2, 13) if fit(certificate_rows, certificate_values, p) is None)
            certificate = contradiction(certificate_rows, certificate_values, prime)
            if certificate is None:
                raise AssertionError('Inconsistent system lacks a contradiction certificate')
            certificate['scope'] = 'all clues' if trained else 'first fragment'
            certificate['plaintext_positions'] = [i for i, _ in cribs] if trained else [cribs[j][0] for j in training_indices]
            outcome['contradiction'] = certificate
        outcomes.append(outcome)
    return {'periods': periods, **ranks, 'crib_output_positions': [j+1 for j in outputs], 'outcomes': outcomes}


def run():
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    results = []
    counts = Counter()
    for name, route in routes(len(ciphertext)).items():
        for periods in product(PERIODS, repeat=2):
            result = analyze(ciphertext, cribs, route, periods)
            result['route'] = name
            results.append(result)
            for outcome in result['outcomes']:
                counts['settings'] += 1
                counts['training_fits'] += outcome['training_fits']
                counts['joint_fits'] += outcome['joint_fits']
                if outcome['training_fits']:
                    counts['trained_with_marginal_conflict'] += bool(outcome['holdout_conflicts'])
                    counts['trained_joint_only_conflicts'] += not outcome['joint_fits'] and not outcome['holdout_conflicts']
                if not outcome['joint_fits']:
                    counts['certificates_mod_'+str(outcome['contradiction']['prime'])] += 1
    report = {'summary': dict(counts), 'cases': results}
    print(json.dumps(report['summary'], indent=2))
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
