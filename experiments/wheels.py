"""Fit two geared alphabet wheels with a shared arbitrary rank permutation."""

from collections import Counter
from math import gcd
from string import ascii_uppercase

from periods import DEFAULT_INPUT, read_cribs


def shift(position, q, offset, a, b, c):
    return (a * position + b * ((position + offset) // q) + c) % 26


def alphabet_for(observations, parameters):
    """Solve differences within components, then pack their translated rank sets."""
    graph = {letter: [] for letter in ascii_uppercase}
    for position, plain, cipher in observations:
        delta = shift(position, *parameters)
        graph[plain].append((cipher, delta))
        graph[cipher].append((plain, -delta))
    assigned = {}
    components = []
    for root in ascii_uppercase:
        if root in assigned:
            continue
        assigned[root] = 0
        component = {root: 0}
        stack = [root]
        while stack:
            letter = stack.pop()
            for other, delta in graph[letter]:
                rank = (assigned[letter] + delta) % 26
                if other in assigned:
                    if assigned[other] != rank:
                        return None
                else:
                    assigned[other] = rank
                    component[other] = rank
                    stack.append(other)
        if len(set(component.values())) != len(component):
            return None
        components.append(component)
    components.sort(key=len, reverse=True)
    offsets = []

    def pack(index, used):
        if index == len(components):
            return True
        component = components[index]
        # Translating all ranks preserves every observation.
        for offset in ((0,) if index == 0 else range(26)):
            mask = sum(1 << ((r + offset) % 26) for r in component.values())
            if used & mask:
                continue
            offsets.append(offset)
            if pack(index + 1, used | mask):
                return True
            offsets.pop()
        return False

    if not pack(0, 0):
        return None
    alphabet = [''] * 26
    for component, offset in zip(components, offsets):
        for letter, rank in component.items():
            alphabet[(rank + offset) % 26] = letter
    return ''.join(alphabet)


def coefficient_rules(observations, q, offset):
    """Use any self-map to fix the constant, preserving all possible solutions."""
    fixed = [i for i, plain, cipher in observations if plain == cipher]
    independent = next((i for i in fixed[1:] if gcd(i - fixed[0], 26) == 1), None)
    for b in range(26):
        if independent is None:
            slopes = range(26)
        else:
            distance = independent - fixed[0]
            carries = (independent + offset) // q - (fixed[0] + offset) // q
            slopes = ((-b * carries * pow(distance, -1, 26)) % 26,)
        for a in slopes:
            constants = ((-a * fixed[0] - b * ((fixed[0] + offset) // q)) % 26,) if fixed else range(26)
            for c in constants:
                if all(shift(i, q, offset, a, b, c) == 0 for i in fixed):
                    yield q, offset, a, b, c


def search(ciphertext, cribs, maximum_period=97):
    observations = [(i - 1, p, ciphertext[i - 1]) for i, p in cribs]
    counts = Counter()
    witnesses = []
    for q in range(1, maximum_period + 1):
        for offset in range(q):
            for parameters in coefficient_rules(observations, q, offset):
                counts['after self-maps'] += 1
                # A bijection maps distinct letters to distinct ranks.
                if any((p == c) != (shift(i, *parameters) == 0) for i, p, c in observations):
                    continue
                counts['after zero shifts'] += 1
                alphabet = alphabet_for(observations, parameters)
                if alphabet is not None:
                    witnesses.append((parameters, alphabet))
    return counts, witnesses


def decode(ciphertext, parameters, alphabet):
    return ''.join(alphabet[(alphabet.index(c) - shift(i, *parameters)) % 26]
                   for i, c in enumerate(ciphertext))


def main():
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    counts, witnesses = search(ciphertext, cribs)
    print('Labelled schedules before constraints:', sum(range(1, 98)) * 26 ** 3)
    print('Filters:', dict(counts))
    print('Fitting schedules:', len(witnesses))
    for parameters, alphabet in witnesses:
        reading = decode(ciphertext, parameters, alphabet)
        assert all(reading[i - 1] == p for i, p in cribs)
        encrypted = ''.join(alphabet[(alphabet.index(p) + shift(i, *parameters)) % 26]
                            for i, p in enumerate(reading))
        assert encrypted == ciphertext
        print(parameters, alphabet, reading)


if __name__ == '__main__':
    main()
