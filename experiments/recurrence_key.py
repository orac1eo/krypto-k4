"""Bound the order of an affine recurrence using consecutive known keystream values."""

from hill_cribs import solve

from material_clue import CONVENTIONS
from periods import DEFAULT_INPUT, read_cribs


def equations(values, order, ciphertext=None):
    """Require k[t] = b + sum(a[j] * k[t-j-1]) on fully known windows."""
    return [[1] + [values[t - j - 1] for j in range(order)]
            + ([] if ciphertext is None else [ciphertext[t - 1]]) + [value]
            for t, value in sorted(values.items())
            if all(t - j - 1 in values for j in range(order))]


def local_coefficients(values, order, ciphertext=None):
    rows = equations(values, order, ciphertext)
    variables = order + 1 + (ciphertext is not None)
    binary = solve(rows, variables, 2)
    thirteen = solve(rows, variables, 13)
    if binary is None or thirteen is None:
        return None
    return tuple((y + 13 * ((x - y) % 2)) % 26 for x, y in zip(binary[1], thirteen[1]))


def main():
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    print('Convention, ciphertext-feedback local bound, equations')
    for index, (plain, cipher, sign) in enumerate(CONVENTIONS):
        values = {pos: (cipher.index(ciphertext[pos - 1]) + sign * plain.index(p)) % 26
                  for pos, p in cribs}
        ranks = {pos: cipher.index(c) for pos, c in enumerate(ciphertext, 1)}
        forced = next(d for d in range(1, 14) if local_coefficients(values, d, ranks) is not None)
        print(index, forced, len(equations(values, forced, ranks)))


if __name__ == '__main__':
    main()
