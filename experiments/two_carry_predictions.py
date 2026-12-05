"""Bound plaintext predictions while leaving unobserved alphabet entries free."""

from math import factorial
from string import ascii_uppercase

from independent_wheels import components_for
from periods import DEFAULT_INPUT, read_cribs
from two_carry_wheels import complete_alphabets, model, scan


def allowed_letters(ciphertext, setting, alphabets, observed_plain, observed_cipher):
    """Exact per-position supports for a fixed packing of observed alphabet entries."""
    q, r, a, b, d = setting
    plain, cipher = alphabets
    free_plain = set(ascii_uppercase) - observed_plain
    free_cipher_ranks = {i for i, letter in enumerate(cipher) if letter not in observed_cipher}
    supports = []
    for i, letter in enumerate(ciphertext):
        cipher_ranks = {cipher.index(letter)} if letter in observed_cipher else free_cipher_ranks
        shift = a * i + b * (i // q) + d * (i // r)
        possible = set()
        for rank in cipher_ranks:
            candidate = plain[(rank - shift) % 26]
            possible.update({candidate} if candidate in observed_plain else free_plain)
        supports.append(possible)
    return supports


def main():
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    observed_plain = {letter for _, letter in cribs}
    observed_cipher = {ciphertext[position - 1] for position, _ in cribs}
    free_counts = 26 - len(observed_plain), 26 - len(observed_cipher)
    print('Unobserved alphabet entries:', free_counts)
    print('Completions per fixed observed packing:', factorial(free_counts[0]) * factorial(free_counts[1]))
    graph = components_for(ciphertext, cribs)
    _, settings = scan(ciphertext, cribs)
    supports = [set() for _ in ciphertext]
    packings = 0
    for setting in settings:
        components, _ = model(graph, *setting[:2])
        alphabets = complete_alphabets(components, setting[2:])
        if alphabets is None:
            continue
        packings += 1
        for union, possible in zip(supports, allowed_letters(ciphertext, setting, alphabets,
                                                           observed_plain, observed_cipher)):
            union.update(possible)
    known = {position for position, _ in cribs}
    print('One observed packing per feasible setting:', packings)
    print('Unknown-position support sizes:', sorted({len(s) for i, s in enumerate(supports, 1) if i not in known}))
    print('Positions still singleton in tested packings:', [(i, ''.join(sorted(s))) for i, s in enumerate(supports, 1)
                                                          if i not in known and len(s) == 1])
    print('These unions are lower bounds over all component translations.')


if __name__ == '__main__':
    main()
