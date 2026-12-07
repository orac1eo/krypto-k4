"""Exactly join all two-carry phases with the fixed keyword-alphabet catalogue."""

import argparse
from collections import defaultdict
from functools import lru_cache
from itertools import product
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from english_model import DATA
from keyword_wheels import catalogue
from periods import DEFAULT_INPUT, read_cribs
from two_carry_wheels import kernel_vectors


def patterns(length, maximum_period=None):
    if length < 1 or (maximum_period is not None and maximum_period < 1):
        raise ValueError('Length and maximum period must be positive')
    groups = {}
    for q in range(1, (maximum_period or length) + 1):
        for offset in range(q):
            vector = tuple((i+offset)//q for i in range(length))
            groups.setdefault(vector, []).append((q, offset))
    return [(labels, vector) for vector, labels in groups.items()]


def cycle_basis(ciphertext, cribs):
    """Build fundamental graph-cycle equations in observation-edge coordinates."""
    forest = defaultdict(list)
    parent = {}
    extra = []

    def root(vertex):
        parent.setdefault(vertex, vertex)
        while parent[vertex] != vertex:
            vertex = parent[vertex]
        return vertex

    for edge, (position, plain) in enumerate(cribs):
        left, right = (0, plain), (1, ciphertext[position-1])
        a, b = root(left), root(right)
        if a == b:
            extra.append((edge, left, right))
        else:
            parent[a] = b
            forest[left].append((right, edge, 1))
            forest[right].append((left, edge, -1))
    potential = {}
    for vertex in parent:
        if vertex in potential:
            continue
        potential[vertex] = [0] * len(cribs)
        stack = [vertex]
        while stack:
            current = stack.pop()
            for other, edge, sign in forest[current]:
                if other not in potential:
                    value = potential[current].copy()
                    value[edge] += sign
                    potential[other] = value
                    stack.append(other)
    basis = []
    for edge, left, right in extra:
        row = [a-b for a, b in zip(potential[left], potential[right])]
        row[edge] += 1
        basis.append(row)
    return basis


def prepare(ciphertext, cribs, alphabets, maximum_period=None):
    basis = cycle_basis(ciphertext, cribs)
    positions = [i-1 for i, _ in cribs]
    seen, repeats = {}, []
    for j, (i, _) in enumerate(cribs):
        letter = ciphertext[i-1]
        if letter in seen:
            repeats.append((seen[letter], j))
        else:
            seen[letter] = j
    if len(repeats) > 12:
        raise ValueError('Packed difference signatures support at most twelve comparisons')
    vectors = patterns(len(ciphertext), maximum_period)
    signatures, group_numbers, entries = [], {}, []
    for labels, vector in vectors:
        values = [vector[i] for i in positions]
        signature = tuple(sum(a*b for a, b in zip(row, values)) % 26 for row in basis)
        if signature not in group_numbers:
            group_numbers[signature] = len(signatures)
            signatures.append(signature)
        entries.append((group_numbers[signature], tuple((values[i]-values[j]) % 26 for i, j in repeats)))
    linear_cycles = tuple(sum(a*b for a, b in zip(row, positions)) % 26 for row in basis)
    linear_differences = tuple((positions[i]-positions[j]) % 26 for i, j in repeats)
    plain_signatures = []
    for alphabet in alphabets:
        value = tuple((alphabet.index(cribs[j][1])-alphabet.index(cribs[i][1])) % 26 for i, j in repeats)
        plain_signatures.append(sum(v << (5*k) for k, v in enumerate(value)))
    return vectors, signatures, entries, linear_cycles, linear_differences, plain_signatures


@lru_cache(maxsize=None)
def coefficients(linear, first, second):
    rows = list(zip(linear, first, second))
    binary, thirteen = list(kernel_vectors(rows, 2)), list(kernel_vectors(rows, 13))
    return [tuple((v+13*((u-v) % 2)) % 26 for u, v in zip(x, y)) for x, y in product(binary, thirteen)]


def run(ciphertext, cribs, alphabets, maximum_period=None):
    vectors, signatures, entries, linear, differences, plain_signatures = prepare(ciphertext, cribs, alphabets, maximum_period)
    groups = len(signatures)
    lines = [f'{len(entries)} {groups} {len(differences)} {len(alphabets)}', ' '.join(map(str, differences))]
    lines.extend(' '.join(map(str, (group, *values))) for group, values in entries)
    lines.append(' '.join(map(str, plain_signatures)))
    for first in signatures:
        for second in signatures:
            values = coefficients(linear, first, second)
            lines.append(str(len(values)))
            lines.extend(' '.join(map(str, value)) for value in values)
    source = Path(__file__).with_suffix('.cpp')
    with TemporaryDirectory(prefix='k4-phased-keywords-') as directory:
        executable = Path(directory) / 'join'
        subprocess.run(['g++', '-O3', '-std=c++17', str(source), '-o', str(executable)], check=True)
        completed = subprocess.run([str(executable)], input='\n'.join(lines)+'\n', text=True,
                                   capture_output=True, check=True)
    output = completed.stdout.splitlines()
    counts = json.loads(output[0])
    hits = [tuple(map(int, row.split())) for row in output[1:]]
    return {'patterns': len(vectors), 'pattern_pairs': len(vectors)*(len(vectors)+1)//2,
            'cycle_equations': len(linear), 'cycle_signatures': groups,
            'keyword_alphabets': len(alphabets), **counts}, hits, vectors


def complete_keyword_hits(ciphertext, cribs, alphabets, vectors, hits):
    if not hits:
        return []
    representatives = {}
    for i, p in cribs:
        representatives.setdefault(ciphertext[i-1], (i-1, p))
    letters = list(representatives)
    index = defaultdict(list)
    for alphabet in alphabets:
        ranks = [alphabet.index(c) for c in letters]
        index[tuple((rank-ranks[0]) % 26 for rank in ranks)].append(alphabet)
    witnesses = []
    for first, second, a, b, d, plain_index in hits:
        plain = alphabets[plain_index]
        shifts = [(a*i+b*v+d*w) % 26 for i, (v, w) in enumerate(zip(vectors[first][1], vectors[second][1]))]
        values = [(plain.index(p)+shifts[i]) % 26 for i, p in representatives.values()]
        for cipher in index.get(tuple((v-values[0]) % 26 for v in values), ()):
            constant = (cipher.index(letters[0])-values[0]) % 26
            reading = ''.join(plain[(cipher.index(c)-shift-constant) % 26] for c, shift in zip(ciphertext, shifts))
            if any(reading[i-1] != p for i, p in cribs):
                raise AssertionError('Keyword join violates a public letter')
            encoded = ''.join(cipher[(plain.index(p)+shift+constant) % 26] for p, shift in zip(reading, shifts))
            if encoded != ciphertext:
                raise AssertionError('Keyword join fails full re-encryption')
            witnesses.append({'first_clock': vectors[first][0][0], 'second_clock': vectors[second][0][0],
                              'coefficients': [a, b, d], 'constant': constant,
                              'alphabets': [plain, cipher], 'reading': reading})
    return witnesses


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--maximum-period', type=int)
    args = parser.parse_args()
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    alphabets = list(catalogue(json.loads((DATA / 'english-words.json').read_text())['counts']))
    counts, hits, vectors = run(ciphertext, cribs, alphabets, args.maximum_period)
    witnesses = complete_keyword_hits(ciphertext, cribs, alphabets, vectors, hits)
    counts.update(keyword_pair_matches=len(witnesses), witnesses=witnesses)
    print(json.dumps(counts, indent=2))


if __name__ == '__main__':
    main()
