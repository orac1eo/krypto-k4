"""Reusable exact row reduction for a fixed matrix over a prime field."""

from math import isqrt


class PrimeFactor:
    def __init__(self, rows, prime):
        if prime < 2 or any(prime % d == 0 for d in range(2, isqrt(prime) + 1)):
            raise ValueError('The modulus must be prime')
        if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
            raise ValueError('Expected a nonempty rectangular matrix')
        self.prime = prime
        self.height, self.width = len(rows), len(rows[0])
        reduced = [[v % prime for v in row] for row in rows]
        transform = [[int(i == j) for j in range(self.height)] for i in range(self.height)]
        pivots = []
        for column in range(self.width):
            k = len(pivots)
            selected = next((i for i in range(k, self.height) if reduced[i][column]), None)
            if selected is None:
                continue
            reduced[k], reduced[selected] = reduced[selected], reduced[k]
            transform[k], transform[selected] = transform[selected], transform[k]
            inverse = pow(reduced[k][column], -1, prime)
            reduced[k] = [v * inverse % prime for v in reduced[k]]
            transform[k] = [v * inverse % prime for v in transform[k]]
            for i in range(self.height):
                if i != k and reduced[i][column]:
                    multiplier = reduced[i][column]
                    reduced[i] = [(a - multiplier * b) % prime for a, b in zip(reduced[i], reduced[k])]
                    transform[i] = [(a - multiplier * b) % prime for a, b in zip(transform[i], transform[k])]
            pivots.append(column)
        self.pivots = tuple(pivots)
        self.rank = len(pivots)
        self.reduced = tuple(map(tuple, reduced))
        self.transform = tuple(map(tuple, transform))

    def _rhs(self, rhs):
        if len(rhs) != self.height:
            raise ValueError('Right-hand side has the wrong length')

    def consistent(self, rhs):
        self._rhs(rhs)
        return all(sum(a * b for a, b in zip(row, rhs)) % self.prime == 0
                   for row in self.transform[self.rank:])

    def solve(self, rhs):
        """Return a particular solution with all free coordinates zero."""
        if not self.consistent(rhs):
            return None
        solution = [0] * self.width
        for column, row in zip(self.pivots, self.transform):
            solution[column] = sum(a * b for a, b in zip(row, rhs)) % self.prime
        return solution

    def weights(self, target):
        """Return w with w A = target, or None when target is outside the row space."""
        if len(target) != self.width:
            raise ValueError('Target has the wrong length')
        remainder = [v % self.prime for v in target]
        weights = [0] * self.height
        for column, row, change in zip(self.pivots, self.reduced, self.transform):
            multiplier = remainder[column]
            if multiplier:
                remainder = [(a - multiplier * b) % self.prime for a, b in zip(remainder, row)]
                weights = [(a + multiplier * b) % self.prime for a, b in zip(weights, change)]
        return None if any(remainder) else weights
