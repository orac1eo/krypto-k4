"""Test position-dependent conjugation of an arbitrary fixed rotor permutation."""

import argparse
from itertools import product
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from periods import ALPHABETS, DEFAULT_INPUT, read_cribs
from phased_keyword_wheels import patterns


CONVENTIONS = list(product(ALPHABETS.values(), repeat=2))


def fit(ciphertext, cribs, carry, a, b, convention):
    plain, cipher = convention
    forward, inverse = {}, {}
    for position, p in cribs:
        shift = (a*(position-1) + b*carry[position-1]) % 26
        x, y = (plain.index(p)+shift) % 26, (cipher.index(ciphertext[position-1])+shift) % 26
        if (x in forward and forward[x] != y) or (y in inverse and inverse[y] != x):
            return None
        forward[x], inverse[y] = y, x
    return forward


def forced_reading(ciphertext, carry, a, b, convention, wiring):
    plain, cipher = convention
    inverse = {y: x for x, y in wiring.items()}
    if len(inverse) == 25:
        missing_x = (set(range(26)) - set(wiring)).pop()
        missing_y = (set(range(26)) - set(inverse)).pop()
        inverse[missing_y] = missing_x
    output = []
    for i, c in enumerate(ciphertext):
        shift = (a*i + b*carry[i]) % 26
        value = inverse.get((cipher.index(c)+shift) % 26)
        output.append('?' if value is None else plain[(value-shift) % 26])
    return ''.join(output)


def run(ciphertext, cribs, maximum_period=None):
    vectors = patterns(len(ciphertext), maximum_period)
    lines = [f'{len(vectors)} {len(cribs)} {len(CONVENTIONS)}',
             ' '.join(str(i-1) for i, _ in cribs)]
    for _, vector in vectors:
        lines.append(' '.join(str(vector[i-1]) for i, _ in cribs))
    for plain, cipher in CONVENTIONS:
        lines.append(' '.join(str(plain.index(p)) for _, p in cribs))
        lines.append(' '.join(str(cipher.index(ciphertext[i-1])) for i, _ in cribs))
    source = Path(__file__).with_suffix('.cpp')
    with TemporaryDirectory(prefix='k4-rotor-') as directory:
        executable = Path(directory) / 'rotor'
        subprocess.run(['g++', '-O3', '-std=c++17', str(source), '-o', str(executable)], check=True)
        completed = subprocess.run([str(executable)], input='\n'.join(lines)+'\n', text=True,
                                   capture_output=True, check=True)
    counts = json.loads(completed.stdout.splitlines()[0])
    survivors = []
    for line in completed.stdout.splitlines()[1:]:
        pattern, convention, a, b = map(int, line.split())
        labels, carry = vectors[pattern]
        wiring = fit(ciphertext, cribs, carry, a, b, CONVENTIONS[convention])
        if wiring is None:
            raise AssertionError('Native rotor witness failed independent partial-bijection check')
        reading = forced_reading(ciphertext, carry, a, b, CONVENTIONS[convention], wiring)
        if any(reading[i-1] != p for i, p in cribs):
            raise AssertionError('Forced rotor reading violates a crib')
        survivors.append({'pattern': pattern, 'clock': labels[0], 'equivalent_clocks': labels,
                          'convention': convention, 'a': a, 'b': b,
                          'known_wiring': len(wiring), 'wiring': sorted(wiring.items()), 'forced_reading': reading})
    return {'patterns': len(vectors), 'conventions': len(CONVENTIONS), **counts, 'survivors': survivors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--maximum-period', type=int)
    args = parser.parse_args()
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    print(json.dumps(run(ciphertext, cribs, args.maximum_period), indent=2))


if __name__ == '__main__':
    main()
