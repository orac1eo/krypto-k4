"""Fit one substitution and independent permutations of contiguous blocks to K4.

Public crib positions are one-based. A bit j in a join mask keeps zero-based
positions j and j+1 in the same block. Each block may have a different size.
"""

import argparse
from collections import defaultdict
from functools import lru_cache
from itertools import combinations, product
from random import Random

from periods import DEFAULT_INPUT, ranges, read_cribs


def reversal_fit(text, cribs, limit):
    """Return the reversed segments in a witness, or None if none exists.

    Unchanged segments can be divided into singletons. Unknown gaps can also
    be filled with singletons. Thus only segments touching a crib need testing.
    """
    known = sorted((i - 1, p) for i, p in cribs)

    @lru_cache(maxsize=None)
    def candidate_blocks(index):
        position, _ = known[index]
        first = known[index - 1][0] + 1 if index else 0
        best_end = {}
        blocks = []
        for left in range(position, max(first, position - limit + 1) - 1, -1):
            for right in range(position, min(len(text), left + limit)):
                assignments = {}
                images = set()
                k = index
                while k < len(known) and known[k][0] <= right:
                    j, plain = known[k]
                    cipher = text[left + right - j]
                    if plain in assignments:
                        if assignments[plain] != cipher:
                            break
                    elif cipher in images:
                        break
                    assignments[plain] = cipher
                    images.add(cipher)
                    k += 1
                else:
                    pairs = tuple(assignments.items())
                    signature = (k, pairs)
                    # Previous left edges are at least this far right. A
                    # contained block with the same equations leaves more room.
                    if right < best_end.get(signature, len(text)):
                        best_end[signature] = right
                        blocks.append((left, right, k, pairs))
        return blocks

    def visit(index, leftmost, table, used):
        if index == len(known):
            return []
        for left, right, k, pairs in candidate_blocks(index):
            if left < leftmost:
                break
            if any(table[p] != c if p in table else c in used for p, c in pairs):
                continue
            extended = table.copy()
            extended.update(pairs)
            remaining = visit(k, right + 1, extended, used | {c for _, c in pairs})
            if remaining is not None:
                return [(left, right)] + remaining
        return None

    return visit(0, 0, {}, set())


def reversal_images(text, start, width):
    """Index distinct-letter images of one window by their partition constraints.

    Segments touching the window are specified by the cuts inside it and the
    two outer edges. Cuts and joins elsewhere are free.
    """
    images = defaultdict(set)
    end = start + width
    for bits in range(1 << (width - 1)):
        interior = [start + i for i in range(1, width) if bits & (1 << (i - 1))]
        for left, right in product(range(start + 1), range(end, len(text) + 1)):
            edges = [left] + interior + [right]
            letters = []
            joins = 0
            for a, b in zip(edges, edges[1:]):
                letters.extend(text[a + b - 1 - j] for j in range(max(a, start), min(b, end)))
                joins |= (1 << (b - 1)) - (1 << a)
            if len(set(letters)) != width:
                continue
            cuts = sum(1 << (i - 1) for i in edges if 0 < i < len(text))
            images["".join(letters)].add((joins, cuts))
    return images


def common_reversal_images(first, second):
    shared = first.keys() & second.keys()
    compatible = {s for s in shared if any(
        not ((left_joins & right_cuts) or (right_joins & left_cuts))
        for left_joins, left_cuts in first[s]
        for right_joins, right_cuts in second[s]
    )}
    return len(shared), len(compatible)


def exceeds_limit(joins, limit):
    """A block of more than limit letters needs limit consecutive joins."""
    run = joins
    for shift in range(1, limit):
        run &= joins >> shift
        if not run:
            break
    return bool(run)


def letter_options(text, cribs, limit):
    """Enumerate feasible ciphertext images of each observed plaintext letter."""
    occurrences = defaultdict(list)
    destinations = defaultdict(list)
    for i, plain in sorted(cribs):
        occurrences[plain].append(i - 1)
    for j, cipher in enumerate(text):
        destinations[cipher].append(j)

    options = {}
    for plain, positions in occurrences.items():
        options[plain] = []
        for cipher, indices in destinations.items():
            choices = [[j for j in indices if abs(i - j) < limit] for i in positions]
            routes = {}
            for mapped in product(*choices):
                # Repeated copies are interchangeable. Within any block they
                # can be matched in sorted order; blocks already preserve order.
                if any(a >= b for a, b in zip(mapped, mapped[1:])):
                    continue
                joins = 0
                for i, j in zip(positions, mapped):
                    joins |= (1 << max(i, j)) - (1 << min(i, j))
                if not exceeds_limit(joins, limit):
                    routes[joins] = mapped
            minimal = []
            # Any strict subset of a bit mask has a smaller integer value.
            for joins in sorted(routes):
                if any((joins & other) == other for other in minimal):
                    continue
                minimal.append(joins)
                options[plain].append((cipher, joins, tuple(zip(positions, routes[joins]))))
    return options


def anagram_fit(options, limit, required_joins=0, required_cuts=0):
    """Choose disjoint ciphertext letters and a common feasible partition."""
    if required_joins & required_cuts or exceeds_limit(required_joins, limit):
        return None

    def visit(remaining, joins, used):
        if not remaining:
            return []
        feasible = {}
        for plain, candidates in remaining.items():
            choices = [option for option in candidates
                       if option[0] not in used and not (option[1] & required_cuts)
                       and not exceeds_limit(joins | option[1], limit)]
            if not choices:
                return None
            feasible[plain] = choices
        plain = min(feasible, key=lambda p: len(feasible[p]))
        for cipher, edges, pairs in feasible.pop(plain):
            rest = visit(feasible, joins | edges, used | {cipher})
            if rest is not None:
                return [(plain, cipher, pairs)] + rest
        return None

    return visit(options, required_joins, set())


def verify_anagram_fit(text, cribs, witness, limit):
    """Check a positional witness independently using explicit cuts and sets."""
    mapping = {}
    targets = {}
    forced = set()
    for plain, cipher, pairs in witness:
        mapping[plain] = cipher
        for i, j in pairs:
            if i in targets or text[j] != cipher:
                return False
            targets[i] = j
            forced.update(range(min(i, j), max(i, j)))
    if len(mapping) != len(set(mapping.values())) or len(targets) != len(set(targets.values())):
        return False
    if set(targets) != {i - 1 for i, _ in cribs}:
        return False
    if any(mapping.get(p) != text[targets[i - 1]] for i, p in cribs):
        return False
    cuts = [0] + [i for i in range(1, len(text)) if i - 1 not in forced] + [len(text)]
    return all(b - a <= limit for a, b in zip(cuts, cuts[1:]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shuffles", type=int, default=0,
                        help="number of fixed-seed ciphertext inventory controls")
    parser.add_argument("--reversal-distance", action="store_true",
                        help="check whether any 21 of the 24 clues admit block reversal")
    args = parser.parse_args()
    text, cribs = read_cribs(DEFAULT_INPUT)
    east = [(i, p) for i, p in cribs if 22 <= i <= 25 or 31 <= i <= 34]
    berlin_clock = [(i, p) for i, p in cribs if 64 <= i <= 74]
    for name, observed, limit in [("both EAST copies", east, len(text)),
                                 ("BERLINCLOCK", berlin_clock, 47),
                                 ("BERLINCLOCK", berlin_clock, 48)]:
        print(f"Reversal, {name}, limit {limit}: {reversal_fit(text, observed, limit) is not None}")

    first, second = (reversal_images(text, start, 4) for start in (21, 30))
    shared, compatible = common_reversal_images(first, second)
    print(f"EAST images: {len(first)} and {len(second)}, {shared} shared, {compatible} compatible")

    if args.reversal_distance:
        east_sites = {i for i, _ in east}

        @lru_cache(maxsize=None)
        def first_fragment_fits(observations):
            return reversal_fit(text, observations, len(text)) is not None

        three_omission_fits = 0
        combined_searches = 0
        for omitted in combinations([i for i, _ in cribs], 3):
            if not compatible and east_sites.isdisjoint(omitted):
                continue
            retained = [(i, p) for i, p in cribs if i not in omitted]
            if any(i >= 64 for i in omitted):
                first_fragment = tuple((i, p) for i, p in retained if i <= 34)
                if not first_fragment_fits(first_fragment):
                    continue
            combined_searches += 1
            three_omission_fits += reversal_fit(text, retained, len(text)) is not None
        print(f"Fitting three-position deletions: {three_omission_fits}"
              f" ({combined_searches} searches after fragment checks)")
        retained = [(i, p) for i, p in cribs if i not in (23, 24, 67, 70)]
        blocks = reversal_fit(text, retained, len(text))
        if blocks is not None:
            print("Twenty-letter witness:", [(a + 1, b + 1) for a, b in blocks if a < b])

    for limit in (10, 11):
        options = letter_options(text, cribs, limit)
        witness = anagram_fit(options, limit)
        print(f"Anagram, all cribs, limit {limit}: {witness is not None}")
        if witness is not None:
            assert verify_anagram_fit(text, cribs, witness, limit)
            for plain, cipher, pairs in sorted(witness):
                print(f"  {plain}->{cipher}", " ".join(f"{i+1}->{j+1}" for i, j in pairs))
            forced_joins, forced_cuts = [], []
            for i in range(1, len(text)):
                bit = 1 << (i - 1)
                if anagram_fit(options, limit, required_cuts=bit) is None:
                    forced_joins.append(i)
                if anagram_fit(options, limit, required_joins=bit) is None:
                    forced_cuts.append(i)
            print("Must join after position:", ranges(forced_joins))
            print("Must cut after position:", ranges(forced_cuts))

    cuts = (1 << 24) | (1 << 68)
    for limit in (11, 12):
        options = letter_options(text, cribs, limit)
        fit = anagram_fit(options, limit, required_cuts=cuts)
        print(f"Anagram, cuts after 25 and 69, limit {limit}: {fit is not None}")

    if args.shuffles:
        rng = Random(8128)
        hits = {10: 0, 11: 0}
        reversals = 0
        for _ in range(args.shuffles):
            letters = list(text)
            rng.shuffle(letters)
            shuffled = "".join(letters)
            reversals += reversal_fit(shuffled, east, len(text)) is not None
            for limit in hits:
                options = letter_options(shuffled, cribs, limit)
                hits[limit] += anagram_fit(options, limit) is not None
        print(f"Inventory shuffles ({args.shuffles}): reversal {reversals}, anagram {hits}")


if __name__ == "__main__":
    main()
