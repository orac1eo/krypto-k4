"""Test a cylindrical worksheet with independent phases for four full turns."""

from itertools import product
from random import Random
from string import ascii_uppercase

from periods import DEFAULT_INPUT, read_cribs


def sector_cell(row, sector, spare, upwards):
    """Index in the sector-by-sector stream, including the extra cell."""
    height = 4 + (sector == spare)
    return 4 * sector + (sector > spare) + (height - row - 1 if upwards else row)


def compatible_routes(text, cribs, width, inverse=False):
    """Count routes that extend to a permutation of the letter alphabet."""
    if len(text) != 4 * width + 1:
        raise ValueError("Expected four complete turns and one extra cell")
    known = {i - 1: letter for i, letter in cribs}

    def pairs(row, start, step, spare, upwards):
        entries = []
        for col in range(width if row < 4 else 1):
            i = row * width + col
            j = sector_cell(row, (start + step * col) % width, spare, upwards)
            if inverse:
                i, j = j, i
            if i in known:
                entries.append((known[i], text[j]))
        mappings = set(entries)
        if len(dict(mappings)) == len(mappings) == len({c for _, c in mappings}):
            return mappings
        return None

    def extend(options, row, forward, backward):
        if row == len(options):
            return 1
        count = 0
        for mappings in options[row]:
            if any(forward.get(p, c) != c or backward.get(c, p) != p for p, c in mappings):
                continue
            count += extend(
                options, row + 1, {**forward, **dict(mappings)},
                {**backward, **{c: p for p, c in mappings}},
            )
        return count

    total = 0
    for spare, upwards in product(range(width), (False, True)):
        fixed = pairs(4, spare, 1, spare, upwards)
        options = []
        for row in range(4):
            candidates = [
                pairs(row, start, step, spare, upwards)
                for start, step in product(range(width), (1, -1))
            ]
            options.append([v for v in candidates if v is not None])
        options.sort(key=len)
        total += extend(options, 0, dict(fixed), {c: p for p, c in fixed})
    return total


def planted():
    text, cribs = read_cribs(DEFAULT_INPUT)
    rng = Random(671989)
    plain = list(text)
    for i, ch in cribs:
        plain[i - 1] = ch
    encoded = rng.sample(ascii_uppercase, 26)
    rows = []
    for row, (start, step) in enumerate(((2, -1), (7, 1), (14, -1), (20, 1))):
        cells = [None] * 24
        for col in range(24):
            cells[(start + step * col) % 24] = row * 24 + col
        rows.append(cells)
    rows.append([96 if c == 11 else None for c in range(24)])
    route = [v for stack in zip(*rows) for v in reversed(stack) if v is not None]
    assert sorted(route) == list(range(len(text)))
    for inverse in (False, True):
        cipher = [""] * len(plain)
        for j, i in enumerate(route):
            if inverse:
                i, j = j, i
            cipher[j] = encoded[ord(plain[i]) - 65]
        count = compatible_routes("".join(cipher), cribs, 24, inverse)
        if not count:
            raise AssertionError("Missed planted cylinder")
        print("Planted", "inverse" if inverse else "forward", "compatible routes:", count)


def main():
    text, cribs = read_cribs(DEFAULT_INPUT)
    planted()
    for inverse in (False, True):
        print("K4", "inverse" if inverse else "forward", "compatible routes:",
              compatible_routes(text, cribs, 24, inverse))


if __name__ == "__main__":
    main()
