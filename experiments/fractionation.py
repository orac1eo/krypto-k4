"""Solve the coordinate constraints of Trifid under one or two arbitrary cubes."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, product
import json
from random import Random
from string import ascii_uppercase

from periods import DEFAULT_INPUT, read_cribs

SYMBOLS = ascii_uppercase + "#"
CELLS = tuple(product(range(3), repeat=3))


def transform(text, source, destination, period, reverse=False):
    """Read source symbols into ternary coordinates, then regroup in the other cube."""
    out = []
    for start in range(0, len(text), period):
        block = [CELLS[source.index(ch)] for ch in text[start:start + period]]
        if reverse:
            flat = tuple(d for cell in block for d in cell)
            rows = [flat[i:i + len(block)] for i in range(0, len(flat), len(block))]
            cells = zip(*rows)
        else:
            flat = tuple(d for axis in zip(*block) for d in axis)
            cells = zip(flat[::3], flat[1::3], flat[2::3])
        out.extend(destination[9 * a + 3 * b + c] for a, b, c in cells)
    return "".join(out)


def coordinate_classes(text, cribs, period, shared=False, reverse=False):
    """Merge digits that must agree when one published plaintext symbol is traced."""
    parents = {}

    def find(node):
        parents.setdefault(node, node)
        while parents[node] != node:
            parents[node] = parents[parents[node]]
            node = parents[node]
        return node

    letters = [{p for _, p in cribs}, set(text)]
    if shared:
        letters = [letters[0] | letters[1]]
    for position, plain in cribs:
        start, j = divmod(position - 1, period)
        start *= period
        length = min(period, len(text) - start)
        for axis in range(3):
            if reverse:
                axis_c, k = divmod(3 * j + axis, length)
            else:
                k, axis_c = divmod(length * axis + j, 3)
            cipher = text[start + k]
            left = find((0, plain, axis))
            right = find((len(letters) - 1, cipher, axis_c))
            parents[left] = right
    return [{ch: tuple(find((side, ch, k)) for k in range(3)) for ch in sorted(names)}
            for side, names in enumerate(letters)]


def exceeds_capacity(sides):
    for cube in sides:
        for n in (1, 2, 3):
            for axes in combinations(range(3), n):
                counts = Counter(tuple(roots[i] for i in axes) for roots in cube.values())
                if max(counts.values(), default=0) > 3 ** (3 - n):
                    return True
    return False


@lru_cache(maxsize=64)
def allowed_cells(shape):
    return tuple(i for i, cell in enumerate(CELLS)
                 if all(d == -1 or cell[k] == d for k, d in enumerate(shape)))


def match_cells(domains):
    """Cover all named letters by distinct cells via augmenting paths."""
    owner = {}

    def augment(ch, seen):
        for cell in domains[ch]:
            if cell in seen:
                continue
            seen.add(cell)
            if cell not in owner or augment(owner[cell], seen):
                owner[cell] = ch
                return True
        return False

    for ch in sorted(domains, key=lambda letter: len(domains[letter])):
        if not augment(ch, set()):
            return None
    return {ch: cell for cell, ch in owner.items()}


def solve(sides, rng=None):
    """Return one feasible set of observed cube ranks, or None after exhaustion."""
    if exceeds_capacity(sides):
        return None
    counts = Counter(r for cube in sides for roots in cube.values() for r in roots)
    variables = [root for root, n in counts.most_common() if n > 1]
    if rng is not None:
        # Alternate traversal finds distinct witnesses for the same equations.
        rng.shuffle(variables)
        variables.sort(key=counts.get, reverse=True)
    values = {}

    def search(depth, highest):
        assignments = []
        for cube in sides:
            domains = {}
            for ch, roots in cube.items():
                cells = allowed_cells(tuple(values.get(r, -1) for r in roots))
                domains[ch] = cells if rng is None else tuple(rng.sample(cells, len(cells)))
            if rng is None and any(n > len(cells)
                                   for cells, n in Counter(domains.values()).items()):
                return None
            match = match_cells(domains)
            if match is None:
                return None
            assignments.append(match)
        if depth == len(variables):
            return assignments
        # A common renaming of the digits in both cubes preserves all equations.
        root = variables[depth]
        for value in range(min(2, highest + 1) + 1):
            values[root] = value
            result = search(depth + 1, max(highest, value))
            if result is not None:
                return result
        del values[root]
        return None

    return search(0, -1)


def complete_cube(ranks, spare=None):
    chars = [""] * 27
    for ch, rank in ranks.items():
        chars[rank] = ch
    if spare is not None:
        chars[spare] = "#"
    unused = iter(ch for ch in SYMBOLS if ch not in chars)
    return "".join(ch or next(unused) for ch in chars)


def alphabetic_witness(text, cribs, period, reverse=False):
    """Check up to 32 complete solutions for a decryption using only A through Z."""
    sides = coordinate_classes(text, cribs, period, reverse=reverse)
    rng = Random(43000 + period)
    for attempt in range(32):
        ranks = solve(sides, rng if attempt else None)
        if ranks is None:
            return None
        p, c = ranks
        cipher = complete_cube(c)
        # Temporarily label plaintext ranks by their indices. Any unused rank
        # can receive the 27th symbol while preserving the observed letters.
        labels = "".join(chr(i) for i in range(27))
        decoded = transform(text, cipher, labels, period, not reverse)
        spare = set(range(27)) - set(map(ord, decoded)) - set(p.values())
        if spare:
            plain = complete_cube(p, min(spare))
            reading = transform(text, cipher, plain, period, not reverse)
            if (any(reading[pos - 1] != ch for pos, ch in cribs) or "#" in reading
                    or transform(reading, plain, cipher, period, reverse) != text):
                raise AssertionError("Invalid alphabetic Trifid witness")
            return plain, cipher, reading
    return None


def periods(text, cribs, shared=False, reverse=False):
    return [period for period in range(1, len(text) + 1)
            if solve(coordinate_classes(text, cribs, period, shared, reverse)) is not None]


def implied_letters(text, cribs, period):
    """Read three coordinate classes at each unknown position of a forward cipher."""
    plain, cipher = coordinate_classes(text, cribs, period)
    labels = {roots: ch for ch, roots in plain.items()}
    known = {i for i, _ in cribs}
    result = {}
    for i in range(len(text)):
        if i + 1 in known:
            continue
        start = i - i % period
        length = min(period, len(text) - start)
        slots = [divmod(axis * length + i - start, 3) for axis in range(3)]
        roots = tuple(cipher[text[start + j]][axis] for j, axis in slots)
        if roots in labels:
            result[i + 1] = labels[roots]
    return result


def planted_controls(cribs):
    record = json.loads(DEFAULT_INPUT.with_name("k3.json").read_text(encoding="ascii"))
    letters = list(record["plaintext"][:97])
    for position, ch in cribs:
        letters[position - 1] = ch
    rng = Random(61822)
    for period in (5, 16, 23):
        p, c = ("".join(rng.sample(SYMBOLS, 27)) for _ in range(2))
        text = transform("".join(letters), p, c, period)
        result = periods(text, cribs)
        if period not in result:
            raise AssertionError("The coordinate solver rejected the generating period")
        print("Planted period:", period, "admissible periods:", result)


def main():
    text, cribs = read_cribs(DEFAULT_INPUT)
    for shared in (True, False):
        print("One cube" if shared else "Two cubes")
        print("First span:", periods(text, cribs[:13], shared))
        print("Both spans:", periods(text, cribs, shared))
    for reverse in (False, True):
        fits = periods(text, cribs, reverse=reverse)
        print("Reverse" if reverse else "Forward", "two-cube periods:", fits)
        witnesses = {p: alphabetic_witness(text, cribs, p, reverse) for p in fits}
        readings = [w[2] for w in witnesses.values() if w is not None]
        print("Constructed A-Z witnesses:", [p for p, w in witnesses.items() if w is not None])
        known = {i for i, _ in cribs}
        common = [i for i, chars in enumerate(zip(*readings), 1)
                  if i not in known and len(set(chars)) == 1]
        print("Hidden positions common to witnesses:", common)
        if not reverse:
            for p in fits:
                print("Period", p, "coordinate implications:", implied_letters(text, cribs, p))
            if 23 in fits:
                third = [ch for ch in ascii_uppercase
                         if solve(coordinate_classes(text, cribs + [(3, ch)], 23)) is not None]
                print("Period 23 possible A-Z letters at position 3:", "".join(third))
    planted_controls(cribs)
    rng = Random(632619)
    hist = Counter()
    for _ in range(19):
        shuffled = "".join(rng.sample(text, len(text)))
        hist[len(periods(shuffled, cribs))] += 1
    print("Shuffles: number of feasible forward periods and frequency:", dict(sorted(hist.items())))


if __name__ == "__main__":
    main()
