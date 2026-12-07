"""Reproduce public PK8–PK10 constructions against the official ciphertexts."""

from hashlib import sha256
import json

from column_order import grid_route
from hill_cribs import solve
from periods import ALPHABETS, DEFAULT_INPUT


ALPHABET = ALPHABETS['KRYPTOS']
FIXTURE = DEFAULT_INPUT.with_name('ctf-late-solutions.json')


def spiral_route(length, width):
    """Read a full rectangle from its top-right corner, moving down first."""
    if width < 1 or length % width:
        raise ValueError('The published spiral requires a complete rectangle')
    top, bottom, left, right = 0, length // width - 1, 0, width - 1
    route = []
    while top <= bottom and left <= right:
        route.extend(row * width + right for row in range(top, bottom + 1))
        right -= 1
        route.extend(bottom * width + column for column in range(right, left - 1, -1))
        bottom -= 1
        if top <= bottom and left <= right:
            route.extend(row * width + left for row in range(bottom, top - 1, -1))
            left += 1
        if top <= bottom and left <= right:
            route.extend(top * width + column for column in range(left, right + 1))
            top += 1
    return route


def transpose(text, route, inverse):
    if not inverse:
        return ''.join(text[source] for source in route)
    result = [''] * len(text)
    for output, source in enumerate(route):
        result[source] = text[output]
    return ''.join(result)


def hill(text, keyword, inverse):
    if len(keyword) != 9 or len(text) % 3:
        raise ValueError('The published Hill layer uses three-letter blocks')
    matrix = [[ALPHABET.index(c) for c in keyword[start:start + 3]] for start in (0, 3, 6)]
    if inverse:
        columns = []
        for column in range(3):
            rows = [row + [int(i == column)] for i, row in enumerate(matrix)]
            binary, thirteen = solve(rows, 3, 2), solve(rows, 3, 13)
            if binary is None or thirteen is None or binary[0] != 3 or thirteen[0] != 3:
                raise ValueError('The Hill matrix must be invertible modulo 26')
            columns.append([(b + 13 * ((a - b) % 2)) % 26 for a, b in zip(binary[1], thirteen[1])])
        matrix = [list(row) for row in zip(*columns)]
    result = []
    for start in range(0, len(text), 3):
        block = [ALPHABET.index(c) for c in text[start:start + 3]]
        result.extend(ALPHABET[sum(a * b for a, b in zip(row, block)) % 26] for row in matrix)
    return ''.join(result)


def transform(text, layers, inverse=False):
    for kind, argument in (reversed(layers) if inverse else layers):
        if kind == 'Q':
            direction = -1 if inverse else 1
            text = ''.join(ALPHABET[(ALPHABET.index(c) + direction * ALPHABET.index(argument[i % len(argument)])) % 26]
                           for i, c in enumerate(text))
        elif kind == 'T':
            if len(text) % len(argument):
                raise ValueError('The published columnar layer requires complete rows')
            order = sorted(range(len(argument)), key=lambda i: (argument[i], i))
            text = transpose(text, grid_route(len(text), order, set()), inverse)
        elif kind == 'S':
            text = transpose(text, spiral_route(len(text), argument), inverse)
        elif kind == 'H':
            text = hill(text, argument, inverse)
        else:
            raise ValueError('Unknown cipher layer')
    return text


def main():
    for record in json.loads(FIXTURE.read_text())['records']:
        encoded = transform(record['plaintext'], record['layers'])
        decoded = transform(record['ciphertext'], record['layers'], inverse=True)
        if encoded != record['ciphertext'] or decoded != record['plaintext']:
            raise AssertionError(f"{record['puzzle']} does not reproduce the official ciphertext")
        digest = sha256(decoded.encode('ascii')).hexdigest()
        if digest != record['plaintext_sha256']:
            raise AssertionError('Plaintext digest differs from the source fixture')
        print(record['puzzle'], 'letters', len(encoded), 'layers', len(record['layers']), 'plaintext SHA-256', digest)


if __name__ == '__main__':
    main()
