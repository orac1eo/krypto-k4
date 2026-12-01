"""Check periodic substitution with an arbitrary permutation at each phase."""

import argparse
from itertools import combinations

from periods import DEFAULT_INPUT, read_cribs


def first_conflict(known, period):
    """Return a pair that violates a permutation in a shared phase, if any."""
    for left, right in combinations(known, 2):
        i, plain_i, cipher_i = left
        j, plain_j, cipher_j = right
        if (j - i) % period == 0 and (plain_i == plain_j) != (cipher_i == cipher_j):
            return left, right
    return None


def predictions(text, known, period):
    """Propagate observed inverse substitutions to unobserved positions."""
    inverse = {(i % period, cipher): plain for i, plain, cipher in known}
    observed = {i for i, _, _ in known}
    return {
        i: inverse[i % period, cipher]
        for i, cipher in enumerate(text, 1)
        if i not in observed and (i % period, cipher) in inverse
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--period", type=int, help="show a witness or forced letters")
    args = parser.parse_args()
    text, cribs = read_cribs(DEFAULT_INPUT)
    known = [(i, plain, text[i - 1]) for i, plain in cribs]
    if args.period is not None:
        if not 1 <= args.period <= len(text):
            parser.error(f"period must be between 1 and {len(text)}")
        conflict = first_conflict(known, args.period)
        if conflict:
            print("Conflicting observations (position, plaintext, ciphertext):", *conflict)
        else:
            print("Forced letters at unknown positions:", predictions(text, known, args.period))
        return

    excluded, compared, distinct = [], [], []
    for period in range(1, len(text) + 1):
        if first_conflict(known, period):
            excluded.append(period)
        elif len({i % period for i, _, _ in known}) < len(known):
            compared.append(period)
        else:
            distinct.append(period)
    print("Contradicted:", *excluded)
    print("Compatible with repeated phases:", *compared)
    print("No repeated phases:", *distinct)


if __name__ == "__main__":
    main()
