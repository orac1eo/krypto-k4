"""Paired known-answer and omitted-mechanism controls at K4 length."""

import json
from collections import Counter
from fractions import Fraction
from math import prod
from random import Random
from string import ascii_uppercase

from crib_benchmark import decrypt, recover, search_models
from periods import DEFAULT_INPUT, read_cribs


def primitive_key(rng, length):
    while True:
        key = [rng.randrange(26) for _ in range(length)]
        if all(key != key[:d] * (length // d) for d in range(1, length) if length % d == 0):
            return key


def add_shifts(plaintext, shifts):
    return "".join(ascii_uppercase[(ascii_uppercase.index(c) + shift) % 26]
                   for c, shift in zip(plaintext, shifts))


def controls(plain, rng, period):
    key = primitive_key(rng, period)
    known = add_shifts(plain, [key[i % period] for i in range(len(plain))])
    omitted = primitive_key(rng, 11)
    longer_key = add_shifts(plain, [omitted[i % 11] for i in range(len(plain))])
    primer = [rng.randrange(26) for _ in range(8)]
    autokey = add_shifts(plain, primer + [ascii_uppercase.index(c) for c in plain[:-8]])
    shuffled = list(known)
    rng.shuffle(shuffled)
    return {"in family": known, "period 11": longer_key,
            "autokey": autokey, "shuffled": "".join(shuffled)}


def main():
    rng = Random(314159)
    models = tuple(search_models())
    k4, cribs = read_cribs(DEFAULT_INPUT)
    observed = {pos - 1 for pos, _ in cribs}
    carrier = json.loads(DEFAULT_INPUT.with_name("k3.json").read_text(encoding="utf-8"))["plaintext"]
    counts = Counter()
    starts = rng.sample(range(len(carrier) - 96), 64)
    for trial, start in enumerate(starts):
        letters = list(carrier[start:start + 97])
        for pos, char in cribs:
            letters[pos - 1] = char
        plain = "".join(letters)
        period = (8, 10)[trial % 2]
        for control, ciphertext in controls(plain, rng, period).items():
            result = recover(ciphertext, cribs, models)
            counts[control, result.status] += 1
            if result.unique is not None:
                decoded = decrypt(ciphertext, result.unique)
                exact = all(p == decoded[i] for i, p in enumerate(plain) if i not in observed)
                counts[control, "exact held-out"] += int(exact)

    for label in ("in family", "period 11", "autokey", "shuffled"):
        print(label, {status: counts[label, status]
                      for status in ("unique", "ambiguous", "no fit", "exact held-out")})

    # Exact expected label count for independent uniform ciphertext letters.
    expected = Fraction()
    shuffled_bound = Fraction()
    largest_count = max(Counter(k4).values())
    for model in models:
        d = len({model.phase(i) for i in observed})
        repeats = len(observed) - d
        expected += Fraction(1, 26 ** repeats)
        # Expose one free draw per phase, then inspect the forced positions.
        denominators = (len(k4) - seen for seen in range(d, len(observed)))
        shuffled_bound += Fraction(largest_count ** repeats, prod(denominators))
    print("IID uniform expected fitting labels:", format(float(expected), ".9g"))
    print("K4 shuffle upper bound on any fit:", format(float(shuffled_bound), ".9g"))


if __name__ == "__main__":
    main()
