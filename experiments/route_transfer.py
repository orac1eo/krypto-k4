"""Test the K3 worksheet widths on K4, skipping empty cells after each turn."""

from collections import Counter, defaultdict
from itertools import combinations, permutations, product

from k3 import column_route
from periods import ALPHABETS, DEFAULT_INPUT, classify, ranges, read_cribs


def two_turn_route(length, first_width, second_width):
    """Return the zero-based input index at each output position."""
    first = column_route(length, first_width)
    return [first[i] for i in column_route(length, second_width)]


def shift_observations(ciphertext, cribs, source_at_cipher, order,
                       plain_alphabet, cipher_alphabet, sign):
    """Return (one-based shift position, required shift) for each known letter.

    The shift advances in plaintext order for shift-first encryption and in
    ciphertext order for route-first encryption. The sign is -1 for C-P
    (Vigenère) and +1 for C+P (Beaufort).
    """
    if order not in ("shift-first", "route-first"):
        raise ValueError(f"Unknown encryption order: {order}")
    if sign not in (-1, 1):
        raise ValueError("The plaintext sign must be -1 or 1")

    cipher_position = [0] * len(ciphertext)
    for output, source in enumerate(source_at_cipher, 1):
        cipher_position[source] = output

    observations = []
    for source, letter in cribs:
        output = cipher_position[source - 1]
        cipher = cipher_alphabet.index(ciphertext[output - 1])
        plain = plain_alphabet.index(letter)
        position = source if order == "shift-first" else output
        observations.append((position, (cipher + sign * plain) % 26))
    return observations


def single_check_null(ciphertext, cribs, route, order):
    """Exact expected count of one-check fits under ciphertext shuffling."""
    positions = [
        source - 1 if order == "shift-first" else route.index(source - 1)
        for source, _ in cribs
    ]
    pairs = []
    for period in range(1, len(ciphertext) + 1):
        repeats = [(i, j) for i, j in combinations(range(len(cribs)), 2)
                   if (positions[i] - positions[j]) % period == 0]
        if len(repeats) == 1:
            i, j = repeats[0]
            pairs.append((cribs[i][1], cribs[j][1]))

    numerator = 0
    configurations = 0
    for cipher in ALPHABETS.values():
        indices = [cipher.index(c) for c in ciphertext]
        differences = Counter((a - b) % 26 for a, b in permutations(indices, 2))
        for plain in ALPHABETS.values():
            for left, right in pairs:
                delta = plain.index(right) - plain.index(left)
                for sign in (-1, 1):
                    configurations += 1
                    numerator += differences[(sign * delta) % 26]
    denominator = len(ciphertext) * (len(ciphertext) - 1)
    return configurations, numerator, denominator


def minimum_exceptions(values, period):
    """Minimum single-position shift changes for a free key of this period."""
    phases = defaultdict(Counter)
    for position, shift in values:
        phases[(position - 1) % period][shift] += 1
    return len(values) - sum(max(counts.values()) for counts in phases.values())


def report(ciphertext, cribs, widths, order):
    route = two_turn_route(len(ciphertext), *widths)
    excluded = compatible = unchecked = 0
    unchecked_periods = set()
    best = {p: len(cribs) for p in range(1, 27)}
    for plain, cipher in product(ALPHABETS, repeat=2):
        for sign, formula in ((-1, "C-P"), (1, "C+P")):
            values = shift_observations(ciphertext, cribs, route, order,
                                        ALPHABETS[plain], ALPHABETS[cipher], sign)
            for period in range(1, len(ciphertext) + 1):
                if period in best:
                    best[period] = min(best[period], minimum_exceptions(values, period))
                verdict, _ = classify(values, period)
                if verdict == "excluded":
                    excluded += 1
                elif verdict == "no repeated residue":
                    unchecked += 1
                    unchecked_periods.add(period)
                else:
                    compatible += 1
                    phases = {(i - 1) % period for i, _ in values}
                    checks = len(values) - len(phases)
                    print(f"  {plain}/{cipher} {formula}, period {period}, "
                          f"equality checks: {checks}")
    print(f"  {excluded} excluded, {compatible} compatible with checks, "
          f"{unchecked} without checks")
    print("  Periods without checks:", ranges(sorted(unchecked_periods)))
    count, num, denom = single_check_null(ciphertext, cribs, route, order)
    print(f"  One-check configurations: {count}; expected fits after a shuffle: "
          f"{num}/{denom} = {num / denom:.4f}")
    return best


def main():
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    minima = []
    for widths in ((42, 14), (14, 42)):
        for order in ("shift-first", "route-first"):
            print(f"Widths {widths[0]} then {widths[1]}, {order}")
            minima.append(report(ciphertext, cribs, widths, order))
    print("Period:minimum local key exceptions across both routes and orders")
    print(" ".join(f"{p}:{min(m[p] for m in minima)}" for p in range(1, 27)))


if __name__ == "__main__":
    main()
