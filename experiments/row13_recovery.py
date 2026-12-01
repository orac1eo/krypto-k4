"""Rank all period-16 split-row shift geometries, then optimize the free alphabet."""

from collections import Counter
from functools import lru_cache
from heapq import heappush, heapreplace
from itertools import product
from math import exp, log
from random import Random
from string import ascii_uppercase

from english_model import heldout_windows, trigram_table
from gromark_search import recover_slots
from language_controls import overlay, score
from parity_transfer import split_components
from periods import DEFAULT_INPUT, read_cribs

PERIOD = 16
SHORTLIST = 16
SWAPS = 4000


def geometries(text, cribs, adjacent):
    """Yield each shift vector once after fixing the common translation."""
    result = split_components(text, cribs, PERIOD, adjacent)
    if result is None:
        return
    groups, components = result
    if {i % PERIOD for i, _ in cribs} != set(range(PERIOD)):
        raise ValueError("The crib positions must observe all sixteen shift phases")
    options = []
    for component in components:
        translations = []
        for add in range(13 if options else 1):
            ranks = [(node, (value + add) % 13) for node, value in component.items()]
            occupied = sum(1 << (13 * groups[node] + value) for node, value in ranks if node in groups)
            phases = [(node, -value % 13) for node, value in ranks if node not in groups]
            translations.append((occupied, phases))
        options.append(translations)

    shifts = [0] * PERIOD

    def visit(depth, used):
        if depth == len(options):
            yield tuple(shifts)
            return
        for mask, phases in options[depth]:
            if not mask & used:
                for phase, value in phases:
                    shifts[phase] = value
                yield from visit(depth + 1, mask | used)
    yield from visit(0, 0)


def slot_sequence(text, shifts, adjacent):
    slots = []
    for i, ch in enumerate(text, 1):
        n = ord(ch) - 65
        row = (n + i) % 2
        col = n // 2 if adjacent else n % 13
        slots.append(row * 13 + (col - shifts[i % PERIOD]) % 13)
    return tuple(slots)


def encrypt(text, alphabet, shifts, adjacent):
    cipher = []
    for i, ch in enumerate(text, 1):
        row, rank = divmod(alphabet.index(ch), 13)
        bit = (row + i) % 2
        col = (rank + shifts[i % PERIOD]) % 13
        n = 2 * col + bit if adjacent else col + 13 * ((bit - col) % 2)
        cipher.append(ascii_uppercase[n])
    return "".join(cipher)


def canonical_triple(values, known):
    free = {}
    return tuple(x if x in known else free.setdefault(x, 26 + len(free)) for x in values)


@lru_cache(maxsize=4)
def partial_table(known):
    """For each template, average the trigram probability over free letter names."""
    probabilities = Counter()
    counts = Counter()
    weights = trigram_table()
    for a, b, c in product(range(26), repeat=3):
        pattern = canonical_triple((a, b, c), known)
        probabilities[pattern] += exp(weights[(a * 26 + b) * 26 + c] / 1000)
        counts[pattern] += 1
    scores = {key: round(1000 * log(total / counts[key])) for key, total in probabilities.items()}
    # A hidden symbol is labeled by its slot plus 26. Keep equal hidden slots
    # equal within a trigram, and distinct free slots distinct.
    table = [0] * (52 ** 3)
    possible = tuple(sorted(known)) + tuple(range(26, 52))
    for a, b, c in product(possible, repeat=3):
        table[(a * 52 + b) * 52 + c] = scores[canonical_triple((a, b, c), known)]
    return table


def recover(cipher, cribs):
    weights = trigram_table()
    known = frozenset(ord(p) - 65 for _, p in cribs)
    partial = partial_table(known)
    known_positions = {i - 1 for i, _ in cribs}
    starts = [i for i in range(len(cipher) - 2) if not known_positions.issuperset(range(i, i + 3))]
    heap = []
    forced = None
    screened = 0
    for adjacent in (False, True):
        for shifts in geometries(cipher, cribs, adjacent):
            slots = slot_sequence(cipher, shifts, adjacent)
            names = list(range(26, 52))
            for pos, ch in cribs:
                names[slots[pos - 1]] = ord(ch) - 65
            pattern = [names[s] for s in slots]
            fixed = {i: x for i, x in enumerate(pattern) if x < 26 and i not in known_positions}
            if forced is None:
                forced = fixed
            else:
                forced = {i: x for i, x in forced.items() if fixed.get(i) == x}
            preview = sum(partial[(pattern[i] * 52 + pattern[i + 1]) * 52 + pattern[i + 2]] for i in starts)
            item = (preview, adjacent, shifts, slots)
            if len(heap) < SHORTLIST:
                heappush(heap, item)
            elif item > heap[0]:
                heapreplace(heap, item)
            screened += 1

    readings = []
    for _, adjacent, shifts, slots in sorted(heap, reverse=True):
        fit = recover_slots(slots, cribs, weights, seed=721, budget=SWAPS)
        labels = dict(zip(slots, fit.plaintext))
        spare = iter(sorted(set(ascii_uppercase) - set(labels.values())))
        alphabet = "".join(labels[i] if i in labels else next(spare) for i in range(26))
        if encrypt(fit.plaintext, alphabet, shifts, adjacent) != cipher:
            raise AssertionError("A ranked reading failed forward encryption")
        readings.append((fit.score, fit.plaintext, adjacent, shifts, alphabet))
    if not readings:
        raise ValueError("No compatible shift geometry")
    return max(readings), forced, screened, [entry[-1] for entry in heap]


def control_pairs(cribs, k4):
    # Match the 13 published plaintext row memberships and randomize all other
    # letters, ranks and shifts. The solver receives only ciphertext and cribs.
    known = {ch: (pos + ord(k4[pos - 1]) - 65) % 2 for pos, ch in cribs}
    for trial, (name, passage) in enumerate(heldout_windows().items()):
        rng = Random(71800 + trial)
        unused = sorted(set(ascii_uppercase) - set(known))
        rng.shuffle(unused)
        rows = []
        for row in (0, 1):
            group = sorted(ch for ch, bit in known.items() if bit == row)
            group.extend(unused.pop() for _ in range(13 - len(group)))
            rng.shuffle(group)
            rows.append("".join(group))
        alphabet = "".join(rows)
        shifts = tuple(rng.randrange(13) for _ in range(PERIOD))
        plain = overlay(passage, cribs)
        positions = {pos - 1 for pos, _ in cribs}
        shuffled = list(plain)
        for row in rows:
            hidden = [i for i, ch in enumerate(plain) if ch in row and i not in positions]
            for i, ch in zip(hidden, rng.sample([plain[j] for j in hidden], len(hidden))):
                shuffled[i] = ch
        for arm, truth in (("English", plain), ("shuffled", "".join(shuffled))):
            yield name, arm, truth, encrypt(truth, alphabet, shifts, bool(trial % 2))


def k4_null_scores(ciphertext, cribs):
    rng = Random(71919)
    fixed = {p - 1 for p, _ in cribs}
    groups = [[i for i, c in enumerate(ciphertext)
               if i not in fixed and (ord(c) - 65) % 2 == bit] for bit in (0, 1)]
    scores = []
    for _ in range(19):
        shuffled = list(ciphertext)
        for group in groups:
            for i, ch in zip(group, rng.sample([ciphertext[j] for j in group], len(group))):
                shuffled[i] = ch
        best, _, _, _ = recover("".join(shuffled), cribs)
        scores.append(best[0])
    return scores


def main():
    k4, cribs = read_cribs(DEFAULT_INPUT)
    known = {pos - 1 for pos, _ in cribs}
    starts = [i for i in range(len(k4) - 2) if not known.issuperset(range(i, i + 3))]
    totals = {"English": Counter(), "shuffled": Counter()}
    scores = {}
    for name, arm, truth, cipher in control_pairs(cribs, k4):
        best, forced, count, shortlisted = recover(cipher, cribs)
        s, reading, *_ = best
        free = [i for i in range(len(k4)) if i not in known and i not in forced]
        matches = sum(reading[i] == truth[i] for i in free)
        shortlist_hit = any(len(set(zip(slots, truth))) == len(set(slots)) == len(set(truth))
                            for slots in shortlisted)
        totals[arm].update(cases=1, exact=int(reading == truth), forced=len(forced), free=len(free),
                           correct=matches, truth_shape_retained=int(shortlist_hit),
                           above_truth=int(s > score(truth, starts, trigram_table())))
        scores[name, arm] = s
        print(name, arm, count, "geometries,", matches, "/", len(free), "unforced letters correct", flush=True)
    print("Controls:", {arm: dict(t) for arm, t in totals.items()})
    print("English above paired shuffle:", sum(scores[n, "English"] > scores[n, "shuffled"] for n in heldout_windows()))
    best, forced, count, _ = recover(k4, cribs)
    print("K4 geometries:", count, "forced:", sorted((i + 1, ascii_uppercase[c]) for i, c in forced.items()))
    print("K4 best score, reading, adjacent indexing, shifts by phase, row alphabet:", best)
    print("Shuffled winners scoring at least as high as K4:", sum(v >= best[0] for (n, a), v in scores.items() if a == "shuffled"))
    null = k4_null_scores(k4, cribs)
    print("K4 histogram, cribs and parity kept:", sum(v >= best[0] for v in null), "of", len(null),
          "shuffles score at least as high as K4,", "range", (min(null), max(null)))


if __name__ == "__main__":
    main()
