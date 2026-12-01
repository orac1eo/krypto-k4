"""Marginal English probability of the letters propagated by the K3 Morse trace."""

import argparse
import hashlib
import math
from collections import Counter
from itertools import product
from operator import mul
from pathlib import Path
from random import Random
from statistics import median
from zipfile import ZipFile

from english_model import ARCHIVE_SHA256, HELD_OUT, archive_letters, trigram_counts
from morse_k3_recovery import k3_windows, shuffle_hidden, slots_and_anchors
from morse_selectors import STATES
from periods import DEFAULT_INPUT, read_cribs


try:
    from math import sumprod
except ImportError:  # Python 3.8--3.11
    def sumprod(xs, ys):
        return sum(map(mul, xs, ys))


class TrigramModel:
    def __init__(self, counts, size):
        self.size = size
        if len(counts) != size * size or any(len(row) != size for row in counts):
            raise ValueError("Expected one next-letter count per trigram")
        weights = [sum(row) + size / 2 for row in counts]
        self.transition = [tuple((v + 0.5) / total for v in row)
                           for total, row in zip(weights, counts)]
        self.columns = [[tuple(self.transition[a * size + b][c] for a in range(size))
                         for c in range(size)] for b in range(size)]
        all_counts = sum(weights)
        self.initial = tuple(v / all_counts for v in weights)
        self.prefixes = [self.initial]

    def step(self, previous, a, b, c):
        """Advance a pair distribution through known letters or -1 wildcards."""
        n = self.size
        following = [0.0] * (n * n)
        next_letters = range(n) if c == -1 else (c,)
        for middle in (range(n) if b == -1 else (b,)):
            start = n * middle
            if a == -1:
                weights = previous[middle::n]
                for last in next_letters:
                    following[start + last] = sumprod(weights, self.columns[middle][last])
            else:
                idx = a * n + middle
                for last in next_letters:
                    following[start + last] = previous[idx] * self.transition[idx][last]
        return following

    def probability(self, mask):
        """Sum probabilities over all texts consistent with a partial reading."""
        n = self.size
        known = [i for i, letter in enumerate(mask) if letter != -1]
        if not known:
            return 1.0
        if len(mask) < 2:
            return sum(self.initial[n * mask[0]:n * (mask[0] + 1)])
        j = max(1, known[0])
        while len(self.prefixes) < j:
            self.prefixes.append(self.step(self.prefixes[-1], -1, -1, -1))
        pair = [v if mask[j - 1] in (-1, i // n) and mask[j] in (-1, i % n) else 0.0
                for i, v in enumerate(self.prefixes[j - 1])]
        for end in range(j + 1, known[-1] + 1):
            pair = self.step(pair, *mask[end - 2:end + 1])
        return sum(pair)


def check_forward_sum():
    counts = ((1, 2), (4, 6), (3, 1), (9, 2))
    weights = [sum(row) + 1 for row in counts]
    total = sum(weights)
    model = TrigramModel(counts, 2)
    for mask in product((-1, 0, 1), repeat=5):
        direct = 0.0
        for text in product(range(2), repeat=len(mask)):
            if any(m != -1 and m != v for m, v in zip(mask, text)):
                continue
            prob = weights[2 * text[0] + text[1]] / total
            for a, b, c in zip(text, text[1:], text[2:]):
                prob *= (counts[2 * a + b][c] + 0.5) / weights[2 * a + b]
            direct += prob
        if not math.isclose(model.probability(mask), direct, rel_tol=1e-12):
            raise AssertionError("Forward sum disagrees with explicit enumeration")


def heldout_counts(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("Unexpected Gutenberg archive SHA-256")
    rows = [[0] * 26 for _ in range(676)]
    with ZipFile(path) as z:
        for name in HELD_OUT:
            text = archive_letters(z, name)
            for a, b, c in zip(text, text[1:], text[2:]):
                rows[(a - 65) * 26 + b - 65][c - 65] += 1
    return rows


def propagated(ciphertext, tape, cribs):
    slots, assigned = slots_and_anchors(ciphertext, tape, cribs)
    return [assigned.get(q, -1) for q in slots]


def region_scores(model, mask, reg, denominators):
    return tuple(math.log(model.probability(mask[part]) / baseline)
                 for part, baseline in zip(reg, denominators))


def controls(ciphertext, tape, cribs, observed, trials):
    rng = Random(92143)
    for _ in range(trials):
        shuffled = shuffle_hidden(ciphertext, tape, cribs, rng)
        yield "within state", propagated(shuffled, tape, cribs)
    rng = Random(92144)
    known = {i - 1 for i, _ in cribs}
    groups = [[j for j, q in enumerate(tape) if q == state and j not in known and observed[j] != -1]
              for state in STATES]
    for _ in range(trials):
        sample = observed.copy()
        for indices in groups:
            letters = rng.sample([observed[j] for j in indices], len(indices))
            for j, letter in zip(indices, letters):
                sample[j] = letter
        yield "fixed sites", sample


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shuffles", type=int, default=999, help="shuffles per control")
    parser.add_argument("--corpus", type=Path, help="also train on the three held-out authors in gutenberg.zip")
    args = parser.parse_args()
    if args.shuffles < 1:
        parser.error("--shuffles must be positive")
    check_forward_sum()
    ct, cribs = read_cribs(DEFAULT_INPUT)
    tape, = [t for d, offset, t in k3_windows(ct, cribs) if (d, offset) == ("reverse", 2143)]
    base = [-1] * len(ct)
    for i, p in cribs:
        base[i - 1] = ord(p) - 65
    real = propagated(ct, tape, cribs)
    extra = [(i, chr(65 + a)) for i, (a, b) in enumerate(zip(real, base), 1) if b == -1 and a != -1]
    print("Forced off-crib letters:", extra, flush=True)
    models = [("training books", TrigramModel(trigram_counts(), 26))]
    if args.corpus:
        models.append(("held-out authors", TrigramModel(heldout_counts(args.corpus), 26)))
    # Each cut conditions on two consecutive crib letters, so the three
    # remaining regions have independent distributions in this Markov model.
    regions = (slice(0, 23), slice(32, 65), slice(72, len(ct)))
    for name, model in models:
        denominators = [model.probability(base[part]) for part in regions]
        pieces = region_scores(model, real, regions, denominators)
        observed = sum(pieces)
        direct = math.log(model.probability(real) / model.probability(base))
        if not math.isclose(observed, direct, abs_tol=1e-10):
            raise AssertionError("Factorization disagrees with the full conditional probability")
        results = {"within state": [], "fixed sites": []}
        fixed_pieces = [[], [], []]
        inventory = Counter(real)
        for label, mask in controls(ct, tape, cribs, real, args.shuffles):
            if Counter(mask) != inventory:
                raise AssertionError("The control changed the propagated-letter inventory")
            values = region_scores(model, mask, regions, denominators)
            results[label].append(sum(values))
            if label == "fixed sites":
                for scores, part in zip(fixed_pieces, values):
                    scores.append(part)
        for label, scores in results.items():
            print(name, label, "log probability", round(observed, 6),
                  "shuffles at least as high", sum(x >= observed for x in scores), "of", len(scores),
                  "min/median/max", *(round(x, 6) for x in (min(scores), median(scores), max(scores))),
                  flush=True)
        for region, value, scores in zip(("1-21", "35-63", "75-97"), pieces, fixed_pieces):
            print(name, "region", region, "fixed-site shuffles at least as high",
                  sum(x >= value for x in scores), "of", len(scores), "K4/median",
                  round(value, 6), round(median(scores), 6))


if __name__ == "__main__":
    main()
