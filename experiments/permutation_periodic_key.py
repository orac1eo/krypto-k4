"""Certify forced duplicate key entries from repeated observed letter pairs."""

import argparse
from hashlib import sha256
import json
from math import gcd, isqrt
from pathlib import Path

from periods import DEFAULT_INPUT, read_cribs
from substitution import first_conflict


def forced_duplicate(ciphertext, cribs, period):
    """A witness disproves distinct phase values; None is not a sufficiency claim."""
    if period < 1:
        raise ValueError('Period must be positive')
    first = {}
    for position, plain in sorted(cribs):
        if not 1 <= position <= len(ciphertext):
            raise ValueError('Observation lies outside the ciphertext')
        pair = plain, ciphertext[position - 1]
        earlier = first.setdefault(pair, position)
        if (position - earlier) % period:
            return {'positions': [earlier, position], 'plaintext_letter': plain,
                    'ciphertext_letter': pair[1],
                    'zero_based_phases': [(earlier - 1) % period, (position - 1) % period],
                    'separation': position - earlier}
    return None


def necessary_periods(ciphertext, cribs, alphabet_size=26):
    """Intersect repeated-pair divisibility with necessary phase bijectivity."""
    if alphabet_size < 1:
        raise ValueError('Alphabet size must be positive')
    first = {}
    constraints = []
    distance_gcd = 0
    known = []
    for position, plain in sorted(cribs):
        if not 1 <= position <= len(ciphertext):
            raise ValueError('Observation lies outside the ciphertext')
        cipher = ciphertext[position - 1]
        pair = plain, cipher
        known.append((position, plain, cipher))
        earlier = first.setdefault(pair, position)
        if position != earlier:
            distance = position - earlier
            distance_gcd = gcd(distance_gcd, distance)
            constraints.append({'positions': [earlier, position], 'plaintext_letter': plain,
                                'ciphertext_letter': cipher, 'distance': distance})
    divisors = None
    if distance_gcd:
        divisors = sorted({value for factor in range(1, isqrt(distance_gcd) + 1)
                           if distance_gcd % factor == 0
                           for value in (factor, distance_gcd // factor)})
    candidates = [period for period in range(1, alphabet_size + 1)
                  if divisors is None or period in divisors]
    checks = [{'period': period, 'phase_bijection_conflict': first_conflict(known, period)}
              for period in candidates]
    return {'repeated_pair_constraints': constraints, 'distance_gcd': distance_gcd,
            'positive_divisors': divisors, 'alphabet_size': alphabet_size,
            'phase_bijection_checks': checks,
            'remaining_necessary_periods': [row['period'] for row in checks
                                           if row['phase_bijection_conflict'] is None]}


def run():
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    certificate = forced_duplicate(ciphertext, cribs, 26)
    return {'reference_sha256': sha256(DEFAULT_INPUT.read_bytes()).hexdigest(),
            'period': 26, 'restriction': 'all 26 numerical key entries are distinct',
            'alphabet_scope': 'any two fixed rank permutations',
            'excluded': certificate is not None, 'certificate': certificate,
            'necessary_period_conditions': necessary_periods(ciphertext, cribs),
            'native_pairs_enumerated': 0,
            'method': 'identical observed letter pairs require equal shifts at distinct phases'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
