"""Test a global plaintext parity class jointly with Trifid and split alphabets."""

import argparse
import hashlib
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from random import Random
from string import ascii_uppercase
from zipfile import ZipFile

from english_model import ARCHIVE_SHA256, COUNTS, HELD_OUT, TRAIN, archive_letters
from fractionation import CELLS, coordinate_classes, periods
from gromark import can_pack
from periods import DEFAULT_INPUT, read_cribs


def bit(text, position):
    return (ascii_uppercase.index(text[position - 1]) + position) % 2


def span_transfer(text, cribs):
    """Condition on each span's count of odd-indexed ciphertext letters and its internal fit."""
    options = []
    for span in (cribs[:13], cribs[13:]):
        labels = sorted({p for _, p in span})
        odd = sum(ascii_uppercase.index(text[i - 1]) % 2 for i, _ in span)
        allowed = []
        for values in product(range(2), repeat=len(labels)):
            colors = dict(zip(labels, values))
            if sum(colors[p] ^ (i % 2) for i, p in span) == odd:
                allowed.append(colors)
        options.append(allowed)
    agree = sum(all(x[p] == y[p] for p in x.keys() & y.keys()) for x, y in product(*options))
    return agree, len(options[0]) * len(options[1])


def trifid_formula(text, cribs, period, reverse=False, ignore_bits=()):
    """CNF for arbitrary independent cubes and a binary label for each plaintext cell."""
    plain, cipher = coordinate_classes(text, cribs, period, reverse=reverse)
    roots = sorted({r for cube in (plain, cipher) for triple in cube.values() for r in triple})
    digits = {r: tuple(range(3 * i + 1, 3 * i + 4)) for i, r in enumerate(roots)}
    clauses = []
    for colors in digits.values():
        clauses.append(colors)
        clauses.extend((-a, -b) for a, b in combinations(colors, 2))
    clauses.append((digits[roots[0]][0],))  # Common renaming of the three digits.
    last = 3 * len(roots)
    equal = {}
    for cube in (plain, cipher):
        for a, b in combinations(cube.values(), 2):
            unequal = []
            for x, y in zip(a, b):
                if x == y:
                    continue
                pair = tuple(sorted((x, y)))
                if pair not in equal:
                    last += 1
                    equal[pair] = last
                    # Equal trits force this literal true. It only occurs
                    # negatively in the address-distinctness constraints.
                    clauses.extend((-l, -r, last) for l, r in zip(digits[x], digits[y]))
                unequal.append(-equal[pair])
            clauses.append(tuple(unequal))
    cell_bits = range(last + 1, last + 28)
    for i in range(len(text)):
        if i + 1 in ignore_bits:
            continue
        start = (i // period) * period
        j = i - start
        length = min(period, len(text) - start)
        if reverse:
            slots = [(k % length, k // length) for k in range(3 * j, 3 * j + 3)]
        else:
            slots = [divmod(axis * length + j, 3) for axis in range(3)]
        address = [cipher[text[start + k]][axis] for k, axis in slots]
        sign = 1 if bit(text, i + 1) else -1
        for cell, label in zip(CELLS, cell_bits):
            clauses.append(tuple(-digits[r][d] for r, d in zip(address, cell)) + (sign * label,))
    return clauses, range(1, 3 * len(roots) + 1)


def satisfiable(clauses, preferred=()):
    """DPLL for clauses of length at most four, indexed by their remaining length."""
    occurrences = defaultdict(int)
    by_length = [0] * 5
    normalized = []
    for clause in clauses:
        terms = tuple(dict.fromkeys(clause))
        if not terms:
            return False
        if any(-lit in terms for lit in terms):
            continue
        if len(terms) > 4:
            raise ValueError("This solver supports clauses with up to four literals")
        marker = 1 << len(normalized)
        normalized.append(terms)
        by_length[len(terms)] |= marker
        for lit in terms:
            occurrences[lit] |= marker
    count = getattr(int, "bit_count", lambda n: bin(n).count("1"))

    def visit(groups, assigned, lit=0):
        units, pairs, triples, quads = groups
        while True:
            if lit:
                assigned |= 1 << abs(lit)
                satisfied = occurrences[lit]
                shortened = occurrences[-lit]
                if units & shortened:
                    return False
                unchanged = ~(satisfied | shortened)
                units = (units & unchanged) | (pairs & shortened)
                pairs = (pairs & unchanged) | (triples & shortened)
                triples = (triples & unchanged) | (quads & shortened)
                quads &= unchanged
            if not units:
                break
            clause = normalized[(units & -units).bit_length() - 1]
            lit = next(x for x in clause if not assigned & (1 << abs(x)))
        remaining = pairs | triples | quads
        if not remaining:
            return True
        active = [x for x in preferred if not assigned & (1 << x)]
        if active:
            def priority(v):
                affected = occurrences[v] | occurrences[-v]
                return 8 * count(pairs & affected) + count(triples & affected)
            decision = max(active, key=priority)
        else:
            clause = normalized[(remaining & -remaining).bit_length() - 1]
            decision = abs(next(x for x in clause if not assigned & (1 << abs(x))))
        state = (units, pairs, triples, quads)
        return visit(state, assigned, decision) or visit(state, assigned, -decision)

    return visit(by_length[1:], 0)


def single_exceptions(text, cribs, period, reverse):
    """Return the off-crib sites at which one relaxed bit makes the joint fit feasible."""
    known = dict(cribs)
    hidden = [i for i in range(1, len(text) + 1) if i not in known]

    def feasible_sites(group):
        if not satisfiable(*trifid_formula(text, cribs, period, reverse, group)):
            # If relaxing a group fails, relaxing any subset also fails.
            return []
        if len(group) == 1:
            return group
        mid = len(group) // 2
        return feasible_sites(group[:mid]) + feasible_sites(group[mid:])

    return [i for k in range(0, len(hidden), 6) for i in feasible_sites(hidden[k:k + 6])]


def split_components(text, cribs, period, adjacent):
    """Compute relative ranks of letters and negative shifts of phases."""
    edges = defaultdict(list)
    groups = {}
    for i, p in cribs:
        n = ascii_uppercase.index(text[i - 1])
        color = bit(text, i)
        if groups.setdefault(p, color) != color:
            return None
        col = n // 2 if adjacent else n % 13
        # Store minus the shift at phase nodes, so their rank is rank(P) - col.
        phase = i % period
        edges[p].append((phase, -col))
        edges[phase].append((p, col))
    assigned = {}
    components = []
    for root in edges:
        if root in assigned:
            continue
        assigned[root] = 0
        stack = [root]
        relative = {}
        occupied = (set(), set())
        while stack:
            node = stack.pop()
            relative[node] = assigned[node]
            if node in groups:
                row = occupied[groups[node]]
                if assigned[node] in row:
                    return None
                row.add(assigned[node])
            for other, delta in edges[node]:
                rank = (assigned[node] + delta) % 13
                if other in assigned:
                    if assigned[other] != rank:
                        return None
                else:
                    assigned[other] = rank
                    stack.append(other)
        components.append(relative)
    return groups, components


def split_fit(text, cribs, period, adjacent):
    """Can two injective rows and a shared periodic shift explain the observations?"""
    result = split_components(text, cribs, period, adjacent)
    if result is None:
        return False
    groups, components = result
    masks = []
    for component in components:
        occupied = (set(), set())
        for node, rank in component.items():
            if node in groups:
                occupied[groups[node]].add(rank)
        masks.append(occupied)
    return can_pack(masks, 13)


def earliest(text, cribs, bound=26):
    return next((p for p in range(1, bound + 1)
                 if any(split_fit(text, cribs, p, a) for a in (False, True))), None)


def trigram_control(path):
    """Count NRT, then measure how often an unseen training trigram occurs in a test window."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("Unexpected Gutenberg archive digest")
    counts = [int(x) for x in COUNTS.read_text(encoding="ascii").split()]
    occurrences = opportunities = windows = covered = 0
    with ZipFile(path) as archive:
        for book in TRAIN + HELD_OUT:
            text = archive_letters(archive, book)
            occurrences += text.count(b"NRT")
            opportunities += len(text) - 2
            if book not in HELD_OUT:
                continue
            windows += len(text) - 96
            last = -1
            for i, (a, b, c) in enumerate(zip(text, text[1:], text[2:])):
                if counts[((a - 65) * 26 + b - 65) * 26 + c - 65]:
                    continue
                # A 97-letter window covers this trigram when it starts at i-94 through i.
                lo, hi = max(0, i - 94, last + 1), min(i, len(text) - 97)
                covered += max(0, hi - lo + 1)
                last = hi
    return occurrences, opportunities, covered, windows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--one-exception", action="store_true",
                        help="also allow any one off-crib site to violate the parity rule")
    parser.add_argument("--corpus", type=Path, help="pinned Gutenberg archive for the English control")
    args = parser.parse_args()
    if args.corpus:
        n, total, windows, all_windows = trigram_control(args.corpus)
        print("NRT occurrences and trigram positions:", n, total)
        print("Test windows containing any unseen training trigram:", windows, "of", all_windows)
    text, cribs = read_cribs(DEFAULT_INPUT)
    a, b = span_transfer(text, cribs)
    print("Within-span conditioned parity transfer:", a, "/", b, "=", Fraction(a, b))
    for reverse in (False, True):
        base = periods(text, cribs, reverse=reverse)
        allowed = [p for p in base if satisfiable(*trifid_formula(text, cribs, p, reverse))]
        print("Reverse" if reverse else "Forward", "crib fits:", base, "also fit global parity:", allowed)
        if args.one_exception:
            repaired = {p: sites for p in base
                        if (sites := single_exceptions(text, cribs, p, reverse))}
            print("Periods and sites repaired by one exception:", repaired)
    for adjacent in (False, True):
        allowed = [p for p in range(1, 27) if split_fit(text, cribs, p, adjacent)]
        print("Adjacent" if adjacent else "Residue", "pair periods through 26:", allowed)
        forced = {}
        known = dict(cribs)
        shortest = min(allowed)
        for i in range(1, len(text) + 1):
            if i in known:
                continue
            domain = [ch for ch in ascii_uppercase if split_fit(text, cribs + [(i, ch)], shortest, adjacent)]
            if len(domain) == 1:
                forced[i] = domain[0]
        print("Forced letters at the shortest period:", forced)
    rng = Random(7216)
    counts = Counter()
    for _ in range(199):
        letters = list(text)
        for parity in range(2):
            ix = [i for i, ch in enumerate(text) if ascii_uppercase.index(ch) % 2 == parity]
            for i, ch in zip(ix, rng.sample([text[i] for i in ix], len(ix))):
                letters[i] = ch
        counts[earliest(letters, cribs)] += 1
    print("First fitting period on parity-preserving shuffles:", dict(counts))


if __name__ == "__main__":
    main()
