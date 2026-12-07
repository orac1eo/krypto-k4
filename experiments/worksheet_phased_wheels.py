"""Test independently phased carry clocks around the two K3 worksheet turns."""

import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from periods import ALPHABETS, DEFAULT_INPUT, read_cribs
from route_transfer import two_turn_route


def observations(ciphertext, cribs, route, order):
    if order not in ('shift-first', 'route-first'):
        raise ValueError('Unknown layer order')
    destinations = [0] * len(route)
    for output, source in enumerate(route):
        destinations[source] = output
    rows = []
    for position, plain in cribs:
        source = position - 1
        output = destinations[source]
        clock = source if order == 'shift-first' else output
        rows.append((clock, plain, ciphertext[output]))
    return rows


def repeated_equations(rows, alphabet):
    first = {}
    equations = []
    for clock, plain, cipher in rows:
        if cipher in first:
            earlier, previous = first[cipher]
            equations.append((earlier, clock, (alphabet.index(plain) - alphabet.index(previous)) % 26))
        else:
            first[cipher] = clock, plain
    return equations


def audit_input(length, rows):
    equations = [repeated_equations(rows, alphabet) for alphabet in ALPHABETS.values()]
    comparisons = len(equations[0])
    lines = [f'{length} {comparisons} {len(ALPHABETS)}']
    lines.extend(f'{first} {second}' for first, second, _ in equations[0])
    lines.extend(' '.join(str(required) for _, _, required in group) for group in equations)
    return '\n'.join(lines) + '\n'


def main():
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    source = Path(__file__).with_name('phased_alphabet_audit.cpp')
    with TemporaryDirectory(prefix='k4-worksheet-phases-') as directory:
        executable = Path(directory) / 'audit'
        subprocess.run(['g++', '-O3', '-std=c++17', str(source), '-o', str(executable)], check=True)
        for widths in ((42, 14), (14, 42)):
            route = two_turn_route(len(ciphertext), *widths)
            for order in ('shift-first', 'route-first'):
                rows = observations(ciphertext, cribs, route, order)
                output = subprocess.run([str(executable)], input=audit_input(len(ciphertext), rows),
                                        text=True, capture_output=True, check=True)
                result = json.loads(output.stdout)
                print(json.dumps({'widths': widths, 'order': order,
                                  'repeat_comparisons': len(repeated_equations(rows, ALPHABETS['A-Z'])),
                                  'patterns': result['patterns'],
                                  'counts': dict(zip(ALPHABETS, result['counts']))}), flush=True)


if __name__ == '__main__':
    main()
