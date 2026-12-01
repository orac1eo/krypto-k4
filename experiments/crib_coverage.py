"""Compute key-phase coverage from clue positions alone, before reading any letters."""

from itertools import product

from periods import DEFAULT_INPUT, read_cribs
from substitution_routes import worksheet_routes


def missing_phases(length, known):
    """For each geometry, return the sets of plaintext positions revealing each missing phase."""
    layouts = []
    for _, destinations in worksheet_routes(length):
        for phases, period in product((range(length), destinations), (8, 10)):
            groups = [frozenset(i + 1 for i, j in enumerate(phases) if j % period == k)
                      for k in range(period)]
            layouts.append([group for group in groups if known.isdisjoint(group)])
    return layouts


def smallest_supplement(layouts):
    """Find a minimum hitting set for the unsampled phases across all layouts."""
    groups = sorted({group for layout in layouts for group in layout}, key=lambda g: tuple(sorted(g)))

    def search(remaining, budget):
        if not remaining:
            return ()
        # Disjoint groups each require their own new position.
        union = set()
        lower_bound = 0
        for group in remaining:
            if union.isdisjoint(group):
                union.update(group)
                lower_bound += 1
        if lower_bound > budget:
            return None
        target = min(remaining, key=len)
        for pos in sorted(target, key=lambda i: (-sum(i in g for g in remaining), i)):
            uncovered = [g for g in remaining if pos not in g]
            rest = search(uncovered, budget - 1)
            if rest is not None:
                return (pos,) + rest
        return None

    for size in range(len(groups) + 1):
        answer = search(groups, size)
        if answer is not None:
            return tuple(sorted(answer))


def main():
    text, cribs = read_cribs(DEFAULT_INPUT)
    known = {i for i, _ in cribs}
    layouts = missing_phases(len(text), known)
    print("Layouts with all phases observed:", sum(not missing for missing in layouts), "/", len(layouts))
    scores = {i: sum(all(i in group for group in missing) for missing in layouts)
              for i in range(1, len(text) + 1) if i not in known}
    best = max(scores.values())
    print("Best single supplementary positions:", [i for i, count in scores.items() if count == best])
    print("Fully covered layouts with one such position:", best)
    print("Minimum supplement for all layouts:", smallest_supplement(layouts))


if __name__ == "__main__":
    main()
