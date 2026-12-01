"""Intersect the five-digit Gromark model with a global plaintext parity partition."""

from collections import Counter, defaultdict
from itertools import combinations

from gromark import chain
from gromark_match import fitting_primers
from periods import DEFAULT_INPUT, read_cribs
from primer_index import ALL, PrimerIndex, numbers, primer_digits


def pair_screen(text, positions, index):
    pairs = [(i, j) for i, j in combinations(positions, 2)
             if text[i] == text[j] and (i - j) % 2]
    available = ALL
    for i, j in pairs:
        available &= ~index.equal_digits(i, j)
    return pairs, set(numbers(available))


def witness(text, digits):
    """Choose cipher ranks and a bit for every used plaintext rank with no cribs."""
    full = (1 << 26) - 1
    groups = defaultdict(lambda: [0, 0])
    for i, (c, d) in enumerate(zip(text, digits), 1):
        bit = (i + ord(c) - 65) % 2
        groups[c][bit] |= 1 << (-d % 26)
    if any(a & b for a, b in groups.values()):
        return None

    def rotate(mask, rank):
        return ((mask << rank) | (mask >> (26 - rank))) & full

    choices = []
    for c, (low, high) in groups.items():
        choices.append((c, [(1 << r, rotate(low, r), rotate(high, r)) for r in range(26)]))

    def place(remaining, used, low, high):
        if not remaining:
            return {}
        options = []
        for c, ranks in remaining:
            live = [(r, a, b) for r, a, b in ranks if not (r & used or a & high or b & low)]
            if not live:
                return None
            options.append((c, live))
        options.sort(key=lambda pair: len(pair[1]))
        c, ranks = options[0]
        for r, a, b in ranks:
            assigned = place(options[1:], used | r, low | a, high | b)
            if assigned is not None:
                assigned[c] = r.bit_length() - 1
                return assigned
        return None

    # All cipher ranks and all bit labels on plaintext ranks can rotate together.
    c, ranks = choices[0]
    choices[0] = (c, ranks[:1])
    return place(choices, 0, 0, 0)


def error_bound(text, stream, positions):
    groups = defaultdict(Counter)
    for i in positions:
        c = text[i]
        groups[c, stream[i]][(i + 1 + ord(c) - 65) % 2] += 1
    return sum(min(counts[0], counts[1]) for counts in groups.values())


def main():
    text, cribs = read_cribs(DEFAULT_INPUT)
    index = PrimerIndex(len(text))
    known = [i - 1 for i, _ in cribs]
    p = "".join(letter for _, letter in cribs)
    c = "".join(text[i] for i in known)
    fitted = set(fitting_primers(index, p, c, known))
    all_positions = range(len(text))
    hidden = sorted(set(all_positions) - set(known))
    for name, subset in (("All positions", all_positions), ("Only hidden positions", hidden)):
        pairs, allowed = pair_screen(text, subset, index)
        print(name, "pairs:", len(pairs), "primers passing:", len(allowed),
              "also fitting public letters:", sorted(fitted & allowed))
        lower = min(error_bound(text, chain(primer_digits(n), len(text)), subset) for n in fitted)
        print("Lower bound on parity exceptions over crib-compatible primers:", lower)
        if name == "All positions":
            for number in sorted(allowed):
                digits = chain(primer_digits(number), len(text))
                ranks = witness(text, digits)
                if ranks is None or len(set(ranks.values())) != len(ranks):
                    raise AssertionError(f"Missing cipher rank assignment for {number}")
                colors = {}
                for i, (ch, digit) in enumerate(zip(text, digits), 1):
                    rank = (ranks[ch] - digit) % 26
                    bit = (i + ord(ch) - 65) % 2
                    if colors.setdefault(rank, bit) != bit:
                        raise AssertionError("A recovered rank needs both parities")
            print("Full parity witnesses without the public letters:", len(allowed))
    certificate = [(1, 6), (2, 13), (5, 92), (11, 88), (17, 60), (53, 94)]
    covered = set()
    for a, b in certificate:
        assert a - 1 in hidden and b - 1 in hidden and (a - b) % 2 and text[a - 1] == text[b - 1]
        covered.update(n for n in fitted if index.equal_digits(a - 1, b - 1) & (1 << n))
    if covered != fitted:
        raise AssertionError("The six-pair certificate missed a fitting primer")
    print("Primers excluded by the six hidden pairs:", len(covered))


if __name__ == "__main__":
    main()
