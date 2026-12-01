"""Place two plaintext fragments in a fractionated Morse ciphertext under one key."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import groupby, product
from math import gcd
from string import ascii_uppercase

from morse_selectors import LETTERS
from periods import DEFAULT_INPUT, read_cribs


MORSE = dict(zip(ascii_uppercase, LETTERS))
TRIPLETS = tuple("".join(group) for group in product(".-x", repeat=3)
                 if group != ("x", "x", "x"))
ALL = (1 << len(TRIPLETS)) - 1


def encode_fragment(letters, word_breaks):
    """Bit i selects a doubled separator after the letter at zero-based index i."""
    parts = [MORSE[letters[0]]]
    for i, letter in enumerate(letters[1:]):
        parts.extend(("xx" if word_breaks & (1 << i) else "x", MORSE[letter]))
    return "".join(parts)


def equality_pattern(items):
    labels = {}
    return tuple(labels.setdefault(item, len(labels)) for item in items)


@lru_cache(maxsize=None)
def matching_triplets(template):
    return sum(1 << i for i, triplet in enumerate(TRIPLETS)
               if all(t == "?" or t == v for t, v in zip(template, triplet)))


def complete_key(domains):
    """Does every ciphertext letter with constraints have a distinct triplet?"""
    assigned = {}

    def augment(letter, visited):
        available = domains[letter]
        while available:
            bit = available & -available
            available ^= bit
            if bit in visited:
                continue
            visited.add(bit)
            if bit not in assigned or augment(assigned[bit], visited):
                assigned[bit] = letter
                return True
        return False

    return all(augment(letter, set()) for letter in domains)


def restrictions(ciphertext, start, tape):
    """Intersect the triplet domains, including partial groups at either end."""
    leading = start % 3
    tape = "?" * leading + tape
    tape += "?" * (-len(tape) % 3)
    domains = {}
    for offset in range(0, len(tape), 3):
        letter = ciphertext[start // 3 + offset // 3]
        mask = matching_triplets(tape[offset:offset + 3])
        domains[letter] = domains.get(letter, ALL) & mask
    return domains


@dataclass
class Placement:
    start: int  # zero-based position of the fragment's first Morse mark
    stop: int   # position immediately after its last mark
    word_breaks: int
    domains: dict


@dataclass
class Scan:
    tested: int
    whole_groups: int
    placements: list


@lru_cache(maxsize=8)
def fragment_templates(letters, flank):
    templates = []
    for breaks in range(1 << (len(letters) - 1)):
        fragment = encode_fragment(letters, breaks)
        tape = "x" + fragment + "x" if flank else fragment
        shapes = []
        for skip in range(3):
            count = max(0, (len(tape) - skip) // 3)
            groups = [tape[i:i + 3] for i in range(skip, skip + 3 * count, 3)]
            shapes.append((count, equality_pattern(groups)))
        templates.append((breaks, tape, shapes))
    return templates


def scan_fragment(ciphertext, letters, flank=True, circular=False):
    """Place a crib linearly, or once per starting trit around a circle."""
    result = Scan(0, 0, [])
    windows = {}
    width = 3 * len(ciphertext)
    text = ciphertext * 2 if circular else ciphertext

    def indexed(length):
        if length not in windows:
            index = defaultdict(list)
            for i in range(len(text) - length + 1):
                index[equality_pattern(text[i:i + length])].append(i)
            windows[length] = index
        return windows[length]

    for breaks, tape, shapes in fragment_templates(tuple(letters), flank):
        if len(tape) > width:
            continue
        limit = width if circular else width - len(tape) + 1
        result.tested += limit
        for skip, (count, pattern) in enumerate(shapes):
            # First complete triplet begins 'skip' trits into the tape.
            for i in indexed(count).get(pattern, ()):
                start = 3 * i - skip
                if not 0 <= start < limit:
                    continue
                result.whole_groups += 1
                domains = restrictions(text, start, tape)
                if complete_key(domains):
                    mark = start + int(flank)
                    result.placements.append(Placement(mark, start + len(tape) - int(flank), breaks, domains))
    return result


def joint_key(left, right):
    domains = left.domains.copy()
    for c, mask in right.domains.items():
        domains[c] = domains.get(c, ALL) & mask
    return complete_key(domains)


def route_counts(ciphertext, stride, first, second, prefix_letters, intervening):
    """Count cyclic placements, then restore the common linear start and crib order."""
    length = len(ciphertext)
    width = 3 * length
    text = "".join(ciphertext[i * stride % length] for i in range(length))
    left = scan_fragment(text, first, circular=True).placements
    right = scan_fragment(text, second, circular=True).placements
    counts = Counter(left=len(left), right=len(right), left_strides=int(bool(left)),
                     right_strides=int(bool(right)), both_strides=int(bool(left and right)),
                     circle_pairs=len(left) * len(right))
    for a, b in product(left, right):
        length_a, length_b = a.stop - a.start, b.stop - b.start
        valid_key = joint_key(a, b)
        counts["circle_shared_key"] += int(valid_key)
        for cut in range(0, width, 3):
            x, y = (a.start - cut) % width, (b.start - cut) % width
            # A flanking separator must fit immediately outside each fragment.
            if x < 1 or x + length_a >= y or y + length_b >= width:
                continue
            counts["ordered"] += 1
            if x < 2 * prefix_letters or y - (x + length_a) < 2 * intervening + 1:
                continue
            counts["positioned"] += 1
            if valid_key:
                counts["shared_key"] += 1
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--routes", action="store_true", help="also scan all cyclic starts and strides")
    args = parser.parse_args()
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    spans = ["".join(pair[1] for _, pair in group) for _, group in
             groupby(enumerate(cribs), key=lambda item: item[1][0] - item[0])]
    for direction, text in (("forward", ciphertext), ("reverse", ciphertext[::-1])):
        for flank in (False, True):
            scans = [scan_fragment(text, span, flank) for span in spans]
            for span, scan in zip(spans, scans):
                print(f"{direction} {span} flank={flank} offsets_and_divisions={scan.tested} "
                      f"whole_groups={scan.whole_groups} allowed={len(scan.placements)}")
            first, second = scans
            common = sum(joint_key(a, b) for a in first.placements for b in second.placements
                         if a.stop < b.start)
            print(f"ordered pairs sharing a key={common}")
    if args.routes:
        first, second = spans
        prefix_letters = cribs[0][0] - 1
        intervening = cribs[len(first)][0] - cribs[len(first) - 1][0] - 1
        total = Counter()
        for stride in range(1, len(ciphertext)):
            if gcd(stride, len(ciphertext)) == 1:
                total.update(route_counts(ciphertext, stride, first, second, prefix_letters, intervening))
        for key in ("left", "right", "left_strides", "right_strides", "both_strides",
                    "circle_pairs", "circle_shared_key", "ordered", "positioned", "shared_key"):
            print(f"{key}={total[key]}")



if __name__ == "__main__":
    main()
