"""Test a K2-style missing worksheet cell under repeating additive and Beaufort keys."""

from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from random import Random

from periods import ALPHABETS, DEFAULT_INPUT, read_cribs


CONVENTIONS = list(product(ALPHABETS.values(), ALPHABETS.values(), (-1, 1)))
PERIOD_LIMIT = 26


def required_shifts(observations, plain, cipher, sign):
    return [(cipher.index(c) + sign * plain.index(p)) % 26 for _, p, c in observations]


def decrypt(ciphertext, alphabet, key, omitted_before=None):
    rank = {letter: i for i, letter in enumerate(alphabet)}
    result = []
    for i, letter in enumerate(ciphertext, 1):
        phase = (i - 1 + (omitted_before is not None and i >= omitted_before)) % len(key)
        result.append(alphabet[(rank[letter] - rank[key[phase]]) % 26])
    return "".join(result)


def finite_search(observations, max_omissions):
    """Count fixed-alphabet fits and necessary common-alphabet tests by period."""
    fixed = [required_shifts(observations, *convention) for convention in CONVENTIONS]
    # Each bit represents a rule allowed by this pair when the key phase repeats.
    # The last two bits encode necessary tests for an arbitrary common alphabet.
    pairs = []
    for i, j in combinations(range(len(observations)), 2):
        pos, p, c = observations[i]
        end, q, d = observations[j]
        mask = sum(1 << k for k, shifts in enumerate(fixed) if shifts[i] == shifts[j])
        if (p == q) == (c == d):
            if (p == c) == (q == d):
                mask |= 1 << len(fixed)
            if (p == d) == (q == c):
                mask |= 1 << (len(fixed) + 1)
        pairs.append((i, j, end - pos, mask))

    largest_gap = observations[-1][0] - observations[0][0] + max_omissions
    divisors = [[p for p in range(1, PERIOD_LIMIT + 1) if gap % p == 0]
                for gap in range(largest_gap + 1)]
    rules = (1 << (len(fixed) + 2)) - 1
    counts = Counter()
    for n in range(max_omissions + 1):
        # A hole before the first or after the last crib adds no relative phase change.
        for cuts in combinations_with_replacement(range(1, len(observations)), n):
            offsets = [sum(cut <= j for cut in cuts) for j in range(len(observations))]
            masks = [rules] * (PERIOD_LIMIT + 1)
            for i, j, gap, permitted in pairs:
                for period in divisors[gap + offsets[j] - offsets[i]]:
                    masks[period] &= permitted
            for period, mask in enumerate(masks[1:], 1):
                for rule in range(len(fixed) + 2):
                    if mask & (1 << rule):
                        counts[n, period, rule] += 1
    return counts


def check_witnesses(text, cribs):
    keyed = ALPHABETS["KRYPTOS"]
    assert decrypt("EWJLLAETG", keyed, "ABSCISSA") == "TIDBYROWS"
    assert decrypt("ESWJLLAETG", keyed, "ABSCISSA") == "TXLAYERTWO"
    assert decrypt("EWJLLAETG", keyed, "ABSCISSA", omitted_before=2) == "TLAYERTWO"

    mixed = "TKLVMRZDPJSUFBOWIYAHGXENQC"
    assert set(mixed) == set(keyed)
    reading = decrypt(text, mixed, "RMQJTSTISXVKSV", omitted_before=64)
    assert all(reading[i - 1] == p for i, p in cribs)

    four_shift_alphabet = "TSRALVCPKZDMJEGYBOFHUNQWIX"
    assert set(four_shift_alphabet) == set(keyed)
    observations = [(i, p, text[i - 1]) for i, p in cribs]
    assert set(required_shifts(observations, four_shift_alphabet, four_shift_alphabet, -1)) == {0, 1, 2, 5}


def main():
    text, cribs = read_cribs(DEFAULT_INPUT)
    check_witnesses(text, cribs)
    rows = [(i, p, text[i - 1]) for i, p in cribs]
    print("K2 suffix and K4 witnesses verified")
    print("Distinct shifts per fixed convention:",
          [len(set(required_shifts(rows, *conv))) for conv in CONVENTIONS])
    counts = finite_search(rows, 3)
    n_fixed = len(CONVENTIONS)
    for n in range(4):
        fixed = {p: sum(counts[n, p, k] for k in range(n_fixed))
                 for p in range(1, PERIOD_LIMIT + 1)}
        print(f"{n} omissions, fixed alphabets, fits by period:",
              {p: count for p, count in fixed.items() if count})
        for k, name in enumerate(("additive", "Beaufort"), n_fixed):
            possible = [p for p in range(1, PERIOD_LIMIT + 1) if counts[n, p, k]]
            print(f"{n} omissions, common alphabet, pair screen, {name}:", possible)

    rng = Random(70831)
    distribution = Counter()
    screen_hits = 0
    for trial in range(199):
        shuffled = list(text)
        rng.shuffle(shuffled)
        if trial == 0:
            reading = decrypt(shuffled, "FXIGMQZDKNAUSEYCVBHLTWPJOR",
                              "ZYPLNSDKCRJSCR", omitted_before=23)
            assert all(reading[i - 1] == p for i, p in cribs)
        observations = [(i, p, shuffled[i - 1]) for i, p in cribs]
        distribution[min(len(set(required_shifts(observations, *conv)))
                         for conv in CONVENTIONS)] += 1
        screen_hits += bool(finite_search(observations, 1)[1, 14, n_fixed])
    print("Smallest shift inventory in 199 shuffles:", dict(sorted(distribution.items())))
    print("Shuffles passing the period-14 common additive screen with one omission:", screen_hits)


if __name__ == "__main__":
    main()
