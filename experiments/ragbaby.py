"""Test ACA Ragbaby word counters against the K4 cribs with unknown word divisions."""

import argparse
import hashlib
import random
import re
from array import array
from collections import Counter, defaultdict
from functools import lru_cache
from math import gcd
from pathlib import Path
from string import ascii_lowercase, ascii_uppercase, digits
from zipfile import ZipFile

from english_model import ARCHIVE_SHA256, HELD_OUT, TRAIN
from gromark import can_pack
from periods import ALPHABETS, DEFAULT_INPUT, read_cribs


def encipher(words, alphabet, first_word=1):
    return [
        "".join(alphabet[(alphabet.index(c) + word + j) % len(alphabet)]
                for j, c in enumerate(token))
        for word, token in enumerate(words, first_word)
    ]


def affine_output_updates(spans, alphabet):
    """Test one output permutation iterated within each uninterrupted span."""
    size = len(alphabet)
    equal_pairs, all_pairs = [], []
    for multiplier in range(size):
        if gcd(multiplier, size) != 1:
            continue
        for offset in range(size):
            update = {letter: alphabet[(multiplier * i + offset) % size]
                      for i, letter in enumerate(alphabet)}
            repeats_fit = injective = True
            for plain, cipher in spans:
                for i, current in enumerate(cipher):
                    for j in range(i + 1, len(plain)):
                        current = update[current]
                        if plain[i] == plain[j] and current != cipher[j]:
                            repeats_fit = False
                        if plain[i] != plain[j] and current == cipher[j]:
                            injective = False
            if repeats_fit:
                equal_pairs.append((multiplier, offset))
                if injective:
                    all_pairs.append((multiplier, offset))
    return equal_pairs, all_pairs


def rank_components(observations, size):
    """Recover ranks up to a common rotation of each connected component."""
    graph = defaultdict(list)
    for plain, cipher, shift in observations:
        graph[plain].append((cipher, shift))
        graph[cipher].append((plain, -shift))

    components = []
    unseen = set(graph)
    while unseen:
        root = min(unseen)
        ranks = {root: 0}
        stack = [root]
        while stack:
            current = stack.pop()
            for letter, delta in graph[current]:
                rank = (ranks[current] + delta) % size
                if letter not in ranks:
                    stack.append(letter)
                    ranks[letter] = rank
                elif ranks[letter] != rank:
                    return None
        occupied = set(ranks.values())
        if len(occupied) != len(ranks):
            return None
        unseen.difference_update(ranks)
        components.append((occupied, set()))
    return components


def first_span(ciphertext, cribs, size=26, free_start=False):
    """Enumerate all attainable states at 22, then all divisions through 34."""
    span = [(p, ciphertext[i - 1]) for i, p in cribs if 22 <= i <= 34]
    assert len(span) == 13 and span[11] == ("S", "S")
    counts = Counter()
    fits = []

    def visit(i, word, offset, divisions, path):
        shift = word + offset - 1
        # At 33 the counter is a multiple of the alphabet size. The word
        # number is a lower bound and the counter rises by at most one per step.
        if i <= 33 and word + (-word % size) > shift + 33 - i:
            return
        plain, cipher = span[i - 22]
        if (plain == cipher) != (shift % size == 0):
            return
        path.append((plain, cipher, shift))
        if i == 34:
            counts["self-maps"] += 1
            pieces = rank_components(path, size)
            if pieces is not None:
                counts["relative ranks"] += 1
                if can_pack(pieces, size):
                    counts["permutation"] += 1
                    fits.append((word, offset, divisions, tuple(path)))
        else:
            visit(i + 1, word, offset + 1, divisions, path)
            visit(i + 1, word + 1, 1, divisions + (i,), path)
        path.pop()

    if free_start:
        for word in range(1, size + 1):
            for offset in range(1, size + 1):
                visit(22, word, offset, (), [])
    else:
        for offset in range(1, 23):
            completed = 22 - offset
            numbers = range(2, completed + 2) if completed else (1,)
            for word in numbers:
                visit(22, word, offset, (), [])
    return counts, fits


def gap_states(word, offset, distance):
    """Word number and offset after distance steps with any division pattern."""
    yield word, offset + distance
    for boundaries in range(1, distance + 1):
        for final_offset in range(1, distance - boundaries + 2):
            yield word + boundaries, final_offset


def both_spans(ciphertext, cribs, first_fits, size=26, stop_at_fit=False):
    """Join every first-span fit to all reachable states at 64."""
    second = [(p, ciphertext[i - 1]) for i, p in cribs if 64 <= i <= 74]
    assert len(second) == 11 and second[-1][0] == second[-1][1]

    @lru_cache(maxsize=None)
    def suffixes(word_at_64, offset_at_64, repeat):
        fits = []

        def visit(i, word, offset, path):
            shift = word + offset - 1
            plain, cipher = second[i - 64]
            if (plain == cipher) != (shift % size == 0) or (i == 66 and shift % size != repeat):
                return
            path.append((plain, cipher, shift))
            if i == 74:
                if rank_components(path, size) is not None:
                    fits.append(tuple(path))
            else:
                visit(i + 1, word, offset + 1, path)
                visit(i + 1, word + 1, 1, path)
            path.pop()

        visit(64, word_at_64, offset_at_64, [])
        return fits

    tally = Counter()
    for word, offset, _, prefix in first_fits:
        assert prefix[6][:2] == second[2]
        for next_word, next_offset in gap_states(word, offset, 30):
            for suffix in suffixes(next_word, next_offset, prefix[6][2] % size):
                tally["separate rank fits"] += 1
                pieces = rank_components(prefix + suffix, size)
                if pieces is not None:
                    tally["joint relative ranks"] += 1
                    if can_pack(pieces, size):
                        tally["permutation"] += 1
                        if stop_at_fit:
                            return tally
    return tally


def symbolic_fit(ciphertext, cribs, compact, fixed_size=None):
    """Decide word-counter compatibility for an integer alphabet size with Z3."""
    import z3

    solver = z3.SolverFor("QF_LIA")
    size = z3.Int("alphabet_size")
    observed = dict(cribs)
    minimum = len(set(ciphertext) | set(observed.values()))
    solver.add(size >= minimum)
    if fixed_size is not None:
        solver.add(size == fixed_size)

    def residue(name):
        value = z3.Int(name)
        solver.add(0 <= value, value < size)
        return value

    def increment(value):
        return z3.If(value + 1 == size, 0, value + 1)

    labels = set(observed.values()) | {ciphertext[i - 1] for i in observed}
    ranks = {letter: residue(f"rank_{ord(letter)}") for letter in sorted(labels)}
    solver.add(z3.Distinct(*ranks.values()))
    anchor = next((p for i, p in sorted(cribs) if p == ciphertext[i - 1]), min(labels))
    solver.add(ranks[anchor] == 0)
    first = min(observed)
    previous = first
    word, shift = residue("first_word"), residue("first_shift")
    positions = sorted(observed) if compact else range(first, max(observed) + 1)
    for i in positions:
        distance = i - previous
        if distance:
            new_word, new_shift = z3.Int(f"w_{i}"), z3.Int(f"s_{i}")
            if compact:
                # With at least one cut, the number of cuts and the length
                # of the final word prefix can use at most 'distance' steps.
                solver.add(z3.Or(
                    z3.And(new_word == word, new_shift == shift + distance),
                    z3.And(word < new_word, new_word <= word + distance,
                           new_word <= new_shift, new_shift <= word + distance)))
            else:
                cut = z3.Bool(f"cut_after_{i - 1}")
                solver.add(new_word == z3.If(cut, increment(word), word))
                solver.add(new_shift == z3.If(cut, increment(word), increment(shift)))
            word, shift = new_word, new_shift
        previous = i
        if i in observed:
            difference = ranks[observed[i]] + shift - ranks[ciphertext[i - 1]]
            # With unwrapped counters, shift <= size - 1 + (i - first).
            # Every coefficient is a literal integer, so the formula is linear.
            wraps = 1 + (i - first + minimum - 1) // minimum if compact else 1
            solver.add(z3.Or(*(difference == k * size for k in range(wraps + 1))))
    result = solver.check()
    if result == z3.unknown:
        raise RuntimeError(solver.reason_unknown())
    return result == z3.sat


def mixed_alphabet_plant(cribs, size):
    """Plant both cribs with an irregular schedule and a rotated word counter."""
    rng = random.Random(2300 + size)
    alphabet = list((ascii_uppercase + digits + ascii_lowercase)[:size])
    rng.shuffle(alphabet)
    alphabet = "".join(alphabet)
    plain = rng.choices(ascii_uppercase, k=97)
    for i, letter in cribs:
        plain[i - 1] = letter
    lengths = (8, 7, 4, 5, 1, 9, 3, 6)
    words = []
    start = 0
    while start < len(plain):
        length = lengths[len(words) % len(lengths)]
        words.append("".join(plain[start:start + length]))
        start += length
    return "".join(encipher(words, alphabet, first_word=size - 7))


def corpus_schedules(path):
    """Count word-aligned 97-letter passages passing necessary K4 conditions."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("Unexpected archive SHA-256")
    with ZipFile(path) as archive:
        for work in (*TRAIN, *HELD_OUT):
            body = archive.read(f"gutenberg/{work}.txt").partition(b"\n")[2].upper()
            starts = array("I")
            trace = array("I")
            for n, match in enumerate(re.finditer(rb"[A-Z]+(?:['-][A-Z]+)*", body), 1):
                length = sum(65 <= c <= 90 for c in match[0])
                starts.append(len(trace))
                trace.extend(range(n, n + length))
            counts = Counter()
            for n, start in enumerate(starts):
                if start + 97 > len(trace):
                    break
                counts["windows"] += 1
                if (trace[start + 32] - n) % 26:
                    continue
                counts["self-map 33"] += 1
                if (trace[start + 73] - n) % 26:
                    continue
                counts["self-map 74"] += 1
                if (trace[start + 27] - trace[start + 65]) % 26:
                    continue
                counts["repeated RP"] += 1
            yield work, [counts[s] for s in ("windows", "self-map 33", "self-map 74", "repeated RP")]


def planted_control(cribs, size):
    """Use the same crib letters and positions and retain the three counter checks."""
    letters = ["X"] * 97
    for i, p in cribs:
        letters[i - 1] = p
    # Three longer words place zero shifts at 33 and 74, and equal shifts
    # at 28 and 66. Every remaining word is a singleton.
    lengths = {1: 8, 35: 39 - size, 67: 4}
    words = []
    start = 1
    while start <= len(letters):
        length = lengths.get(start, 1)
        words.append("".join(letters[start - 1:start - 1 + length]))
        start += length
    alphabet = "".join(dict.fromkeys("KRYPTOSABCDEFGHIJKLMNOPQRSTUVWXYZ"))
    if size == 36:
        alphabet += "0123456789"
    ciphertext = "".join(encipher(words, alphabet, 1 + size - 26))
    _, fits = first_span(ciphertext, cribs, size, free_start=(size == 36))
    return bool(both_spans(ciphertext, cribs, fits, size, stop_at_fit=True)["permutation"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="pinned NLTK Gutenberg archive")
    parser.add_argument("--smt", action="store_true",
                        help="cross-check all alphabet sizes with two Z3 integer models")
    args = parser.parse_args()
    plain = "WORD DIVISIONS ARE KEPT".split()
    alphabet = "GROSBEAKCDFHILMNPQTUVWYZ"
    cipher = encipher(plain, alphabet)
    assert cipher == "YBBL HNGQDUFGL DEF HFYR".split()
    known = [(p, c, n + j) for n, (a, b) in enumerate(zip(plain, cipher), 1)
             for j, (p, c) in enumerate(zip(a, b))]
    assert can_pack(rank_components(known, len(alphabet)), len(alphabet))
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    print("ACA example:", " ".join(cipher))
    print("Distinct K4 ciphertext letters:", len(set(ciphertext)))
    known = dict(cribs)
    spans = [("".join(known[i] for i in range(lo, hi + 1)), ciphertext[lo - 1:hi])
             for lo, hi in ((26, 34), (70, 74))]
    for name, alpha in ALPHABETS.items():
        repeated, exact = affine_output_updates(spans, alpha)
        print(f"Affine output update in {name}: repeats={repeated}, all pairs={exact}")
    for size, free in ((26, False), (36, False), (26, True), (36, True)):
        _, fits = first_span(ciphertext, cribs, size, free)
        joined = both_spans(ciphertext, cribs, fits, size)
        print(f"size={size} free_start={free} first={len(fits)} "
              f"separate={joined['separate rank fits']} "
              f"joint={joined['joint relative ranks']} full={joined['permutation']}")
        if not free and size == 26:
            patterns = {divisions for _, _, divisions, _ in fits}
            breaks = Counter((24 in p, 33 in p) for p in patterns)
            print("Distinct first-span break patterns, by cut after 24 and 33:", sorted(breaks.items()))
    for size in (26, 36):
        assert planted_control(cribs, size)
        print(f"Planted {size}-symbol two-span control: compatible")
    if args.smt:
        for compact in (False, True):
            name = "gap" if compact else "letter"
            fits = symbolic_fit(ciphertext, cribs, compact)
            print(f"Integer model ({name}), any alphabet size: {'SAT' if fits else 'UNSAT'}")
            for size in (26, 43):
                plant = mixed_alphabet_plant(cribs, size)
                assert symbolic_fit(plant, cribs, compact, fixed_size=size)
                print(f"Integer model ({name}), planted size {size}: SAT")
    if args.archive:
        for work, counts in corpus_schedules(args.archive):
            print(work, *counts)


if __name__ == "__main__":
    main()
