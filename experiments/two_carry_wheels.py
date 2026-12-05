"""Test two anchored carry counters with independent arbitrary rank alphabets."""

from collections import Counter
from itertools import product
from string import ascii_uppercase

from independent_wheels import components_for, symbolic
from english_model import trigram_table
from gromark_search import _scored_starts
from language_controls import score
from periods import DEFAULT_INPUT, read_cribs


def kernel_vectors(rows, prime):
    """Enumerate the nullspace of a three-column homogeneous system over a prime."""
    matrix = [[x % prime for x in row] for row in rows]
    pivots = []
    for column in range(3):
        pivot = next((i for i in range(len(pivots), len(matrix)) if matrix[i][column]), None)
        if pivot is None:
            continue
        at = len(pivots)
        matrix[at], matrix[pivot] = matrix[pivot], matrix[at]
        inverse = pow(matrix[at][column], -1, prime)
        matrix[at] = [(x * inverse) % prime for x in matrix[at]]
        for i, row in enumerate(matrix):
            if i != at:
                factor = row[column]
                matrix[i] = [(x - factor * y) % prime for x, y in zip(row, matrix[at])]
        pivots.append(column)
    free = [j for j in range(3) if j not in pivots]
    for values in product(range(prime), repeat=len(free)):
        vector = [0] * 3
        for j, value in zip(free, values):
            vector[j] = value
        for i, column in enumerate(pivots):
            vector[column] = -sum(matrix[i][j] * vector[j] for j in free) % prime
        yield tuple(vector)


def model(graph, q, r):
    left, _ = symbolic(graph, q, 0)
    right, _ = symbolic(graph, r, 0)
    components = [{v: (x, y, second[v][1]) for v, (x, y) in first.items()}
                  for first, second in zip(left, right)]
    labels = {v: value for component in components for v, value in component.items()}
    cycles = set()
    for vertex, edges in graph.items():
        for other, i, sign in edges:
            delta = (sign * i, sign * (i // q), sign * (i // r))
            cycles.add(tuple((x + d - y) % 26 for x, d, y in zip(labels[vertex], delta, labels[other])))
    return components, cycles


def injective(components, coefficients):
    for component in components:
        values = [set(), set()]
        for (side, _), terms in component.items():
            rank = sum(a * b for a, b in zip(terms, coefficients)) % 26
            if rank in values[side]:
                return False
            values[side].add(rank)
    return True


def complete_alphabets(components, coefficients):
    """Pack observed components in both rank domains, then fill unused letters."""
    if not injective(components, coefficients):
        return None
    ranked = [{vertex: sum(a * b for a, b in zip(terms, coefficients)) % 26
               for vertex, terms in component.items()} for component in components]
    ranked.sort(key=len, reverse=True)
    offsets = []

    def pack(index, used):
        if index == len(ranked):
            return True
        for offset in ((0,) if index == 0 else range(26)):
            masks = tuple(sum(1 << ((rank + offset) % 26)
                              for (domain, _), rank in ranked[index].items() if domain == side)
                          for side in (0, 1))
            if any(mask & old for mask, old in zip(masks, used)):
                continue
            offsets.append(offset)
            if pack(index + 1, tuple(mask | old for mask, old in zip(masks, used))):
                return True
            offsets.pop()
        return False

    if not pack(0, (0, 0)):
        return None
    alphabets = [[''] * 26 for _ in range(2)]
    for component, offset in zip(ranked, offsets):
        for (side, letter), rank in component.items():
            alphabets[side][(rank + offset) % 26] = letter
    for alphabet in alphabets:
        missing = iter(c for c in ascii_uppercase if c not in alphabet)
        for i, letter in enumerate(alphabet):
            if not letter:
                alphabet[i] = next(missing)
    return tuple(''.join(alphabet) for alphabet in alphabets)


def decode(ciphertext, setting, alphabets):
    q, r, a, b, d = setting
    plain, cipher = alphabets
    return ''.join(plain[(cipher.index(c) - a*i - b*(i//q) - d*(i//r)) % 26]
                   for i, c in enumerate(ciphertext))


def scan(ciphertext, cribs, maximum_period=97):
    graph = components_for(ciphertext, cribs)
    counts = Counter()
    survivors = []
    for q in range(1, maximum_period + 1):
        for r in range(q, maximum_period + 1):
            components, cycles = model(graph, q, r)
            binary = list(kernel_vectors(cycles, 2))
            thirteen = list(kernel_vectors(cycles, 13))
            counts['period pairs'] += 1
            counts['cycle-consistent schedules'] += len(binary) * len(thirteen)
            for x, y in product(binary, thirteen):
                coefficients = tuple((v + 13 * ((u - v) % 2)) % 26 for u, v in zip(x, y))
                if injective(components, coefficients):
                    counts['injective within components'] += 1
                    survivors.append((q, r, *coefficients))
    return counts, survivors


def main():
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    counts, survivors = scan(ciphertext, cribs)
    print('Counts:', dict(counts))
    print('Survivors requiring joint alphabet packing:', len(survivors))
    print('Surviving period pairs:', sorted(Counter((q, r) for q, r, *_ in survivors).items()))
    graph = components_for(ciphertext, cribs)
    complete = []
    for setting in survivors:
        q, r, *coefficients = setting
        components, _ = model(graph, q, r)
        alphabets = complete_alphabets(components, coefficients)
        if alphabets is not None:
            reading = decode(ciphertext, setting, alphabets)
            assert all(reading[i-1] == p for i, p in cribs)
            plain, cipher = alphabets
            a, b, d = coefficients
            encoded = ''.join(cipher[(plain.index(p) + a*i + b*(i//q) + d*(i//r)) % 26]
                              for i, p in enumerate(reading))
            assert encoded == ciphertext
            complete.append((setting, alphabets, reading))
    print('Schedules with two complete alphabets:', len(complete))
    if complete:
        print('First enumerated witness:', complete[0])
        starts = _scored_starts(len(ciphertext), {i - 1 for i, _ in cribs})
        print('First arbitrary completion hidden-site score:', score(complete[0][2], starts, trigram_table()) / 1000)


if __name__ == '__main__':
    main()
