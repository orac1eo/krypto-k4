"""Check a proposed Gromark reading with independently permuted alphabets."""

from collections import Counter, defaultdict
from itertools import combinations
from math import gcd
from string import ascii_uppercase

from gromark import chain
from periods import DEFAULT_INPUT, read_cribs
from primer_index import PrimerIndex, numbers, primer_digits


def _relative_ranks(plain, cipher, digits, size):
    """Eliminate plaintext ranks, then solve differences between cipher ranks."""
    parents = {}

    def find(c):
        parent, offset = parents[c]
        if parent != c:
            root, delta = find(parent)
            parents[c] = root, (offset + delta) % size
        return parents[c]

    first = {}
    for p, c, digit in zip(plain, cipher, digits):
        parents.setdefault(c, (c, 0))
        if p not in first:
            first[p] = c, digit
            continue
        other, previous = first[p]
        root, offset = find(c)
        other_root, other_offset = find(other)
        # rank(c) - rank(other) = digit - previous.
        delta = (digit - previous - offset + other_offset) % size
        if root != other_root:
            parents[root] = other_root, delta
        elif delta:
            return None

    groups = defaultdict(lambda: ({}, {}))
    for c in parents:
        root, offset = find(c)
        groups[root][1][c] = offset
    for p, (c, d) in first.items():
        root, offset = find(c)
        groups[root][0][p] = (offset - d) % size
    for left, right in groups.values():
        if len(set(left.values())) != len(left) or len(set(right.values())) != len(right):
            return None
    return sorted(groups.values(), key=lambda pair: len(pair[0]) + len(pair[1]), reverse=True)


def _translations(groups, size):
    """Choose a translation for each component, preserving both bijections."""
    full = (1 << size) - 1
    masks = [(sum(1 << v for v in p.values()), sum(1 << v for v in c.values()))
             for p, c in groups]
    offsets = [0] * len(groups)

    def place(i, used_p, used_c):
        if i == len(masks):
            return True
        p, c = masks[i]
        for offset in range(size):
            if not (used_p & p or used_c & c):
                offsets[i] = offset
                if place(i + 1, used_p | p, used_c | c):
                    return True
            p = ((p << 1) & full) | (p >> (size - 1))
            c = ((c << 1) & full) | (c >> (size - 1))
        return False

    # The global rotation lets the first component have offset zero.
    return offsets if not masks or place(1, *masks[0]) else None


def alphabet_ranks(plain, cipher, digits, size=26):
    """Return one pair of rank maps for the observed letters, or None."""
    if len(plain) != len(cipher) or len(plain) != len(digits) or size < 1:
        raise ValueError("Expected equally long observations and a positive alphabet size")
    groups = _relative_ranks(plain, cipher, digits, size)
    if groups is None:
        return None
    offsets = _translations(groups, size)
    if offsets is None:
        return None
    result = ({}, {})
    for offset, pair in zip(offsets, groups):
        for mapping, ranks in zip(result, pair):
            mapping.update((k, (v + offset) % size) for k, v in ranks.items())
    return result


def compatible(plain, cipher, digits, size=26):
    """Can complete permutation alphabets produce every observed pair?"""
    return alphabet_ranks(plain, cipher, digits, size) is not None


def fitting_primers(index, plain, cipher, positions=None):
    """Yield every five-digit primer compatible with the supplied observations."""
    if positions is None:
        positions = range(len(plain))
    length = max(positions, default=-1) + 1
    for number in numbers(index.prefilter(plain, cipher, positions)):
        digits = chain(primer_digits(number), length)
        if compatible(plain, cipher, [digits[i] for i in positions]):
            yield number


def affine_signature(digits, size=26):
    """Canonicalize streams under an additive bias and an invertible multiplier."""
    differences = [(d - digits[0]) % size for d in digits]
    return min(tuple((a * d) % size for d in differences)
               for a in range(1, size) if gcd(a, size) == 1)


def _complete(mapping):
    free = iter(sorted(set(range(26)) - set(mapping.values())))
    return {c: mapping[c] if c in mapping else next(free) for c in ascii_uppercase}


def primer_diagnosis(text, cribs, streams):
    """Compare equality patterns, affine orbits, and full feasible readings."""
    ix = [i - 1 for i, _ in cribs]
    plain = "".join(p for _, p in cribs)
    cipher = "".join(text[i] for i in ix)
    equal_pairs = [(i, j) for i, j in combinations(range(len(text)), 2) if text[i] == text[j]]
    signatures = Counter(tuple(d[i] == d[j] for i, j in equal_pairs) for d in streams.values())
    affine = defaultdict(list)
    witnesses = {}
    for number, digits in streams.items():
        affine[affine_signature(digits)].append(number)
        p, c = alphabet_ranks(plain, cipher, [digits[i] for i in ix])
        labels = {v: k for k, v in _complete(p).items()}
        ranks = _complete(c)
        reading = "".join(labels[(ranks[y] - d) % 26] for y, d in zip(text, digits))
        if any(reading[i - 1] != x for i, x in cribs):
            raise AssertionError("Alphabet witness violates a crib")
        witnesses[number] = tuple(other for other, stream in streams.items()
                                  if compatible(reading, text, stream))
    return signatures, affine, witnesses


def extra_letter_support(text, cribs, streams):
    """For each possible new crib letter, return the primers that can realize it."""
    known = {i - 1 for i, _ in cribs}
    plain = "".join(p for _, p in cribs)
    cipher = "".join(text[i - 1] for i, _ in cribs)
    observed = {n: [ds[i - 1] for i, _ in cribs] for n, ds in streams.items()}
    unseen = sorted(set(ascii_uppercase) - set(plain))
    # Permuting names absent from the cribs preserves all equations.
    letters = sorted(set(plain)) + unseen[:1]
    result = {}
    for i, c in enumerate(text):
        if i in known:
            continue
        support = {p: tuple(n for n, ds in streams.items()
                            if compatible(plain + p, cipher + c, observed[n] + [ds[i]]))
                   for p in letters}
        for p in unseen[1:]:
            support[p] = support[unseen[0]]
        result[i + 1] = support
    return result


def _report_extra_letters(support, affine):
    family = {n: members[0] for members in affine.values() for n in members}
    labels = {i: max(map(len, row.values())) for i, row in support.items()}
    counts = {i: {p: len({family[n] for n in fits}) for p, fits in row.items()}
              for i, row in support.items()}
    families = {i: max(row.values()) for i, row in counts.items()}
    for name, costs in (("primer labels", labels), ("distinct families", families)):
        best = min(costs.values())
        print("Smallest worst case in", name, best, "at", [i for i in costs if costs[i] == best])
    for i in families:
        if families[i] == min(families.values()):
            print("Position", i, "by letter (label and family counts):",
                  {p: (len(support[i][p]), counts[i][p]) for p in ascii_uppercase})
    domains = {i: sum(bool(fits) for fits in row.values()) for i, row in support.items()}
    for i in domains:
        if domains[i] == min(domains.values()):
            print("Narrowest letter domain:", i, "allows", domains[i], "letters, worst case",
                  labels[i], "labels,", families[i], "families")
    for i, row in support.items():
        for p, fits in row.items():
            if len(fits) == 1:
                print("One primer if position", i, "is", p, ":", fits[0])


def main():
    text, cribs = read_cribs(DEFAULT_INPUT)
    ix = [i - 1 for i, _ in cribs]
    plain = "".join(p for _, p in cribs)
    cipher = "".join(text[i] for i in ix)
    index = PrimerIndex(len(text))
    surviving = {n: chain(primer_digits(n), len(text))
                 for n in fitting_primers(index, plain, cipher, ix)}
    signatures, affine, witnesses = primer_diagnosis(text, cribs, surviving)
    print("Crib-compatible primers:", len(surviving))
    print("Equality signature sizes:", dict(sorted(Counter(signatures.values()).items())))
    print("Affine classes:", len(affine))
    print("Shared affine classes:", [v for v in affine.values() if len(v) > 1])
    print("Distinct sets of primers fitting the constructed readings:", len(set(witnesses.values())))
    for number, fits in witnesses.items():
        if len(fits) != 1 or fits[0] != number:
            print("Reading constructed with", number, "fits", *fits)
    _report_extra_letters(extra_letter_support(text, cribs, surviving), affine)


if __name__ == "__main__":
    main()
