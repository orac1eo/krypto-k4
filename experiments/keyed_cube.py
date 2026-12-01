"""Fix one Trifid cube by a keyword and complete the other cube exactly."""

import argparse
import hashlib
import re
from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path
from zipfile import ZipFile

from english_model import ARCHIVE_SHA256, TRAIN
from fractionation import CELLS, SYMBOLS, allowed_cells, coordinate_classes, match_cells
from periods import ALPHABETS, DEFAULT_INPUT, read_cribs


WORDS = ("", "KRYPTOS", "PALIMPSEST", "ABSCISSA", "EAST", "NORTHEAST", "BERLIN", "CLOCK",
         "EASTNORTHEAST", "BERLINCLOCK", "WORLDCLOCK")
PERIODS = (5, 7, 10, 16, 23, 29)


def constraints(sides, fixed_side):
    origin = {}
    comparisons = []
    for letter, roots in sides[fixed_side].items():
        for axis, root in enumerate(roots):
            digit = 3 * SYMBOLS.index(letter) + axis
            if root in origin:
                comparisons.append((origin[root], digit))
            else:
                origin[root] = digit
    other = sides[1 - fixed_side]
    # Every non-singleton equality joins the two sides. Remaining free
    # digits occur in just one letter and matching can assign them locally.
    unresolved = Counter(r for roots in other.values() for r in roots if r not in origin)
    if any(n != 1 for n in unresolved.values()):
        raise ValueError("The unknown cube has unresolved coupled digits")
    shapes = {ch: tuple(origin.get(r) for r in roots) for ch, roots in other.items()}
    return comparisons, shapes


def feasible(ranks, plan):
    comparisons, shapes = plan
    if any(ranks[a] != ranks[b] for a, b in comparisons):
        return False
    domains = {ch: allowed_cells(tuple(ranks[j] if j is not None else -1 for j in indices))
               for ch, indices in shapes.items()}
    return match_cells(domains) is not None


def corpus_words(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("Unexpected corpus archive digest")
    with ZipFile(path) as books:
        words = {word.decode("ascii") for book in TRAIN for word in
                 re.findall(b"[A-Z]+", books.read(f"gutenberg/{book}.txt").partition(b"\n")[2].upper())}
    return sorted(words)


def scan(words, orientations):
    text, cribs = read_cribs(DEFAULT_INPUT)
    plans = {(p, side): constraints(coordinate_classes(text, cribs, p), side)
             for p in PERIODS for side in (0, 1)}
    cubes = {"".join(dict.fromkeys(word + alphabet)) + "#" for word in words
             for alphabet in ALPHABETS.values()}
    hits = defaultdict(list)
    for cube in sorted(cubes):
        cells = [CELLS[cube.index(ch)] for ch in SYMBOLS]
        for axes, reflect in orientations:
            ranks = tuple(2 - cell[a] if flip else cell[a] for cell in cells for a, flip in zip(axes, reflect))
            for label, plan in plans.items():
                if feasible(ranks, plan):
                    hits[label].append((cube, axes, reflect))
    return cubes, hits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, help="pinned gutenberg.zip used for Stage 5")
    args = parser.parse_args()
    identity = ((0, 1, 2), (False, False, False))
    # With the other cube free, simultaneous reflection of all three digits
    # in both cubes is a relabeling. Fixing the first reflection covers both.
    orientations = [(axes, (False, a, b)) for axes in permutations(range(3))
                    for a, b in product((False, True), repeat=2)]
    cases = [("historical and public-clue words", WORDS, orientations)]
    if args.corpus:
        cases.append(("training-corpus words", corpus_words(args.corpus), [identity]))
    for name, words, transforms in cases:
        cubes, hits = scan(words, transforms)
        print(name, len(words), "words,", len(cubes), "distinct base cubes,", len(transforms), "orientations")
        print("Compatible fixed cubes by (period, side):", {k: len(v) for k, v in sorted(hits.items())})
        for k, v in sorted(hits.items()):
            print("First compatible cube:", k, v[0])


if __name__ == "__main__":
    main()
