"""Test affine shift recurrences on the two contiguous K4 plaintext fragments."""

from itertools import product

from periods import ALPHABETS, DEFAULT_INPUT, read_cribs


def coefficient_solutions(keys, order, prime):
    """Fit k[i] = bias + sum(coeff[j] * k[i-order+j]) over a prime field."""
    rows = [[x % prime for x in (*keys[i - order:i], 1, keys[i])]
            for i in range(order, len(keys))]
    pivots = []
    for col in range(order + 1):
        slot = len(pivots)
        pivot = next((r for r in range(slot, len(rows)) if rows[r][col]), None)
        if pivot is None:
            continue
        rows[slot], rows[pivot] = rows[pivot], rows[slot]
        scale = pow(rows[slot][col], -1, prime)
        basis = [x * scale % prime for x in rows[slot]]
        rows[slot] = basis
        for r, row in enumerate(rows):
            if r != slot and row[col]:
                rows[r] = [(x - row[col] * y) % prime for x, y in zip(row, basis)]
        pivots.append(col)

    if any(row[-1] for row in rows[len(pivots):]):
        return
    free = [j for j in range(order + 1) if j not in pivots]
    for values in product(range(prime), repeat=len(free)):
        params = [0] * (order + 1)
        for j, value in zip(free, values):
            params[j] = value
        for col, row in zip(pivots, rows):
            params[col] = (row[-1] - sum(row[j] * params[j] for j in free)) % prime
        yield tuple(params)


def extend(keys, parameters, length, modulus):
    """Continue a fitted sequence from its last observed state."""
    *weights, bias = parameters
    sequence = list(keys)
    while len(sequence) < length:
        recent = sequence[-len(weights):]
        sequence.append((bias + sum(w * x for w, x in zip(weights, recent))) % modulus)
    return sequence


def lag_coefficients(deltas, order):
    """A fixed lag removes the bias, leaving a homogeneous recurrence."""
    return [a for a in product(range(26), repeat=order)
            if all((sum(x * y for x, y in zip(a, deltas[i - order:i])) - deltas[i]) % 26 == 0
                   for i in range(order, len(deltas)))]


def main():
    ciphertext, observations = read_cribs(DEFAULT_INPUT)
    first = [(i, p) for i, p in observations if 22 <= i <= 34]
    later = [(i, p) for i, p in observations if 64 <= i <= 74]
    distance = later[-1][0] - first[0][0] + 1
    for cipher_name, cipher in ALPHABETS.items():
        deltas = [(cipher.index(ciphertext[i + 9]) - cipher.index(ciphertext[i])) % 26
                  for i in range(21, 25)]
        print(f"{cipher_name} lag-9 differences: {deltas}")
        print("Orders 1 and 2, surviving lag coefficients:",
              *(len(lag_coefficients(deltas, order)) for order in (1, 2)))
        for plain_name, plain in ALPHABETS.items():
            for sign in (-1, 1):
                keys = [(cipher.index(ciphertext[i - 1]) + sign * plain.index(p)) % 26
                        for i, p in first]
                target = [(cipher.index(ciphertext[i - 1]) + sign * plain.index(p)) % 26
                          for i, p in later]
                print(f"  Plain {plain_name}, cipher {cipher_name}, sign {sign:+d}")
                # A 13-letter training window gives seven equations for six weights and a bias.
                mod2 = list(coefficient_solutions(keys, 6, 2))
                mod13 = list(coefficient_solutions(keys, 6, 13))
                print("    Order 6 training fits modulo 26:", len(mod2) * len(mod13))
                for binary, other in product(mod2, mod13):
                    # Each residue mod 13 has two lifts, exactly one of the required parity.
                    params = tuple(y + 13 * ((x - y) % 2) for x, y in zip(binary, other))
                    predicted = extend(keys, params, distance, 26)[-len(later):]
                    letters = "".join(plain[sign * (shift - cipher.index(ciphertext[i - 1])) % 26]
                                      for shift, (i, _) in zip(predicted, later))
                    print(f"      coefficients and bias {params}, predicted {letters}")
                # Addition and subtraction coincide mod 2. Each sign gives the same screen.
                if sign == -1:
                    for order in (9, 10):
                        fits = list(coefficient_solutions(keys, order, 2))
                        hits = sum(extend(keys, row, distance, 2)[-len(later):]
                                   == [value % 2 for value in target] for row in fits)
                        print(f"    Order {order} modulo 2: {len(fits)} training fits, "
                              f"{hits} exact holdout fits")


if __name__ == "__main__":
    main()
