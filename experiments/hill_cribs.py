"""Solve aligned Hill decryption equations over the two prime factors of 26."""

from collections import Counter
from itertools import product

from periods import ALPHABETS, DEFAULT_INPUT, read_cribs


def solve(rows, variables, prime):
    """Return coefficient rank and a particular solution, or None on conflict."""
    matrix = [[v % prime for v in row] for row in rows]
    pivots = []
    for column in range(variables):
        pivot = next((i for i in range(len(pivots), len(matrix)) if matrix[i][column]), None)
        if pivot is None:
            continue
        at = len(pivots)
        matrix[at], matrix[pivot] = matrix[pivot], matrix[at]
        inverse = pow(matrix[at][column], -1, prime)
        matrix[at] = [v * inverse % prime for v in matrix[at]]
        for i, row in enumerate(matrix):
            if i != at:
                factor = row[column]
                matrix[i] = [(x - factor * y) % prime for x, y in zip(row, matrix[at])]
        pivots.append(column)
    if any(not any(row[:variables]) and row[-1] for row in matrix):
        return None
    answer = [0] * variables
    for i, column in enumerate(pivots):
        answer[column] = matrix[i][-1]
    return len(pivots), answer


def equations(ciphertext, cribs, size, offset, plain_alphabet, cipher_alphabet, affine):
    """Use every known output of an inverse Hill map, including partial cribs."""
    groups = [[] for _ in range(size)]
    for position, letter in cribs:
        start = offset + ((position - 1 - offset) // size) * size
        if start < 0 or start + size > len(ciphertext):
            continue
        values = [cipher_alphabet.index(c) for c in ciphertext[start:start + size]]
        groups[position - 1 - start].append(values + ([1] if affine else []) + [plain_alphabet.index(letter)])
    return groups


def scan(ciphertext, cribs, sizes=(2, 3, 4)):
    for size in sizes:
        for offset, plain_name, cipher_name, affine in product(range(size), ALPHABETS, ALPHABETS, (False, True)):
            groups = equations(ciphertext, cribs, size, offset, ALPHABETS[plain_name], ALPHABETS[cipher_name], affine)
            ranks = []
            conflict = None
            for prime in (2, 13):
                solutions = [solve(rows, size + affine, prime) for rows in groups]
                if any(s is None for s in solutions):
                    conflict = prime
                    break
                ranks.append(sum(s[0] for s in solutions))
            yield (size, offset, plain_name, cipher_name, affine), conflict, ranks


def main():
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    counts = Counter()
    for setting, conflict, ranks in scan(ciphertext, cribs):
        counts[setting[0], conflict] += 1
        if conflict is None:
            print('Consistent inverse map requiring invertibility check', setting, ranks)
    print('Block size, first conflicting prime, labelled settings')
    for label, count in sorted(counts.items()):
        print(*label, count)
    print('Larger blocks: size, consistent settings, total, free parameters mod2 and mod13')
    for size in range(5, 9):
        results = list(scan(ciphertext, cribs, (size,)))
        survivors = [(size * (size + setting[-1]) - ranks[0],
                      size * (size + setting[-1]) - ranks[1])
                     for setting, conflict, ranks in results if conflict is None]
        print(size, len(survivors), len(results), sorted(set(survivors)))
    print('Consistent larger maps still require an invertible matrix and unknown-letter validation.')


if __name__ == '__main__':
    main()
