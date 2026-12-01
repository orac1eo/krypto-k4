"""Use Morse character boundaries as the restart schedule of an aligned K4 cipher."""

import argparse
import json
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
from random import Random

from english_model import heldout_windows
from interrupted_key import shifts, span_layouts
from language_controls import overlay
from periods import ALPHABETS, DEFAULT_INPUT, read_cribs


SOURCE = DEFAULT_INPUT.with_name("morse.json")


def read_fragments(path):
    records = json.loads(path.read_text(encoding="utf-8"))["fragments"]
    tracks = {}
    for record in records:
        name, groups = record["id"], record["groups"]
        if name in tracks or not groups or any(not s or set(s) - {".", "-"} for s in groups):
            raise ValueError(f"Invalid mark groups for {name}")
        tracks[name] = tuple(len(s) for s in groups)
    return tracks


def placements(lengths, positions, mode, size):
    """Assign source phases to one-based K4 positions in both reading directions."""
    for direction in (lengths, lengths[::-1]):
        track = tuple(j for length in direction for j in range(length))
        if mode == "cycle":
            for start in range(len(track)):
                yield tuple(track[(start + i - 1) % len(track)] for i in positions)
        else:
            first, last = (1, size) if mode == "whole" else (positions[0], positions[-1])
            for start in range(len(track) - (last - first + 1) + 1):
                yield tuple(track[start + i - first] for i in positions)


def additive_minimum(ranks):
    """Allow every break and an unrestricted phase at the first disclosure."""
    for length in range(len(set(ranks)), len(ranks) + 1):
        if any(next(span_layouts(ranks, length, first), None) is not None for first in range(26)):
            return length
    raise AssertionError("The full sequence fits without interruption")


def add_pairs(forward, reverse, phases, pairs, alphabet_size):
    """Fit pairs and return their likelihood ratio against uniform ciphertext."""
    occupied = Counter(q for q, _ in forward)
    ratio = 1.0
    for phase, (plain, cipher) in zip(phases, pairs):
        if (phase, plain) in forward:
            if forward[phase, plain] != cipher:
                return 0.0
            ratio *= alphabet_size
        else:
            if (phase, cipher) in reverse:
                return 0.0
            ratio *= alphabet_size / (alphabet_size - occupied[phase])
            forward[phase, plain] = cipher
            reverse[phase, cipher] = plain
            occupied[phase] += 1
    return ratio


def permutation_score(phases, train, check, alphabet_size=26):
    enc, dec = {}, {}
    split = len(train)
    trained = add_pairs(enc, dec, phases[:split], train, alphabet_size)
    if not trained:
        return None
    predicted = [dec.get((q, c)) for q, (_, c) in zip(phases[split:], check)]
    correct = sum(value == p for value, (p, _) in zip(predicted, check))
    wrong = sum(value is not None and value != p for value, (p, _) in zip(predicted, check))
    conditional = add_pairs(enc, dec, phases[split:], check, alphabet_size)
    return correct, wrong, trained, trained * conditional


def additive_score(phases, ranks, split):
    required = {}
    for phase, rank in zip(phases[:split], ranks[:split]):
        if required.setdefault(phase, rank) != rank:
            return None
    predicted = [required.get(phase) for phase in phases[split:]]
    correct = sum(v == r for v, r in zip(predicted, ranks[split:]))
    wrong = sum(v is not None and v != r for v, r in zip(predicted, ranks[split:]))
    extends = all(required.setdefault(phase, rank) == rank
                  for phase, rank in zip(phases[split:], ranks[split:]))
    return correct, wrong, extends


class Results:
    def __init__(self):
        self.placements = 0
        self.predictions = Counter()
        self.compatible = Counter()
        self.training_mass = 0.0
        self.joint_mass = 0.0

    def add(self, result):
        self.placements += 1
        if result is None:
            return
        correct, wrong, trained, joint = result
        self.predictions[correct, wrong] += 1
        if joint:
            self.compatible[correct] += 1
        self.training_mass += trained
        self.joint_mass += joint

    def likelihood(self):
        return self.joint_mass / self.training_mass if self.training_mass else None


def measure(tracks, positions, train, check, mode, size, conventions=()):
    score = Results()
    additive = Counter()
    for lengths in tracks.values():
        for phases in placements(lengths, positions, mode, size):
            score.add(permutation_score(phases, train, check))
            for ranks in conventions:
                result = additive_score(phases, ranks, len(train))
                if result is not None:
                    additive[result] += 1
    return score, additive


def print_score(mode, score):
    print(mode, "labelled placements", score.placements, "train", sum(score.predictions.values()),
          "joint", sum(score.compatible.values()), "training predictions (correct, wrong)",
          sorted(score.predictions.items()), "joint by correct predictions", sorted(score.compatible.items()),
          "holdout likelihood ratio", score.likelihood())


def compatible_tracks(tracks, ct, cribs, split):
    """Decode any off-crib sites fixed by each jointly compatible schedule."""
    observed = {i for i, _ in cribs}
    pairs = [(p, ct[i - 1]) for i, p in cribs]
    for name, lengths in tracks.items():
        for phases in placements(lengths, range(1, len(ct) + 1), "cycle", len(ct)):
            known = [phases[i - 1] for i, _ in cribs]
            fit = permutation_score(known, pairs[:split], pairs[split:])
            if fit is None or not fit[3]:
                continue
            inverse = {(phases[i - 1], ct[i - 1]): p for i, p in cribs}
            reading = tuple((i, inverse[q, c]) for i, (q, c) in enumerate(zip(phases, ct), 1)
                            if i not in observed and (q, c) in inverse)
            yield name, reading


def distinct_orders(counts, length, prefix=()):
    """Permute a multiset of group lengths without labelling identical lengths."""
    if len(prefix) == length:
        yield prefix
        return
    for value in counts:
        if counts[value]:
            counts[value] -= 1
            yield from distinct_orders(counts, length, prefix + (value,))
            counts[value] += 1


def exact_reorderings(lengths, positions, train, check, size):
    seen = set()
    fits = 0
    for order in distinct_orders(Counter(lengths), len(lengths)):
        if order in seen:
            continue
        orbit = {s[i:] + s[:i] for s in (order, order[::-1]) for i in range(len(s))}
        seen.update(orbit)
        score, _ = measure({"trial": order}, positions, train, check, "cycle", size)
        if score.compatible:
            fits += len(orbit)
    return fits, len(seen)


def shuffle_groups(tracks, rng):
    shuffled = {}
    for name, lengths in tracks.items():
        values = list(lengths)
        rng.shuffle(values)
        shuffled[name] = tuple(values)
    return shuffled


def calibration(tracks, positions, train, check, size, real, trials):
    rng = Random(91203)
    observed = sum(real.compatible.values())
    joint = Counter()
    train_totals = []
    for _ in range(trials):
        shuffled = shuffle_groups(tracks, rng)
        score, _ = measure(shuffled, positions, train, check, "cycle", size)
        joint[sum(score.compatible.values())] += 1
        train_totals.append(sum(score.predictions.values()))
    print("Cycle, shuffled sources:", trials, "training-fit range", (min(train_totals), max(train_totals)),
          "joint-fit histogram", sorted(joint.items()),
          "joint counts >= observed", sum(n for k, n in joint.items() if k >= observed))


def planted_controls(tracks, cribs, split):
    """Encrypt held-out passages under a labelled cycle and independent tables."""
    rng = Random(91301)
    alphabet = ALPHABETS["A-Z"]
    positions = [i for i, _ in cribs]
    all_phases = [phases for lengths in tracks.values()
                  for phases in placements(lengths, range(1, 98), "cycle", 97)]
    compatible = []
    forced = []
    above_all_shuffles = 0
    for passage in heldout_windows().values():
        plain = overlay(passage, cribs)
        phases = rng.choice(all_phases)
        keys = [dict(zip(alphabet, rng.sample(alphabet, len(alphabet)))) for _ in range(max(phases) + 1)]
        cipher = "".join(keys[q][p] for q, p in zip(phases, plain))
        observed = [(plain[i - 1], cipher[i - 1]) for i in positions]
        train, check = observed[:split], observed[split:]
        actual = [phases[i - 1] for i in positions]
        correct, wrong, _, joint = permutation_score(actual, train, check)
        assert joint and wrong == 0
        forced.append(correct)
        real, _ = measure(tracks, positions, train, check, "cycle", len(cipher))
        compatible.append(sum(real.compatible.values()))
        rivals = []
        for _ in range(39):
            null, _ = measure(shuffle_groups(tracks, rng), positions, train, check, "cycle", len(cipher))
            rivals.append(null.likelihood() or 0.0)
        above_all_shuffles += real.likelihood() > max(rivals)
    print("Planted cycles", len(forced), "correct forced letters under the generating schedule",
          sorted(Counter(forced).items()), "joint-fit range", (min(compatible), max(compatible)),
          "predictive likelihood above all 39 shuffles", above_all_shuffles)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--shuffles", type=int, default=199)
    parser.add_argument("--plants", action="store_true", help="test twelve planted texts against shuffled sources")
    parser.add_argument("--exact-orders", action="store_true", help="enumerate all within-fragment group orders")
    args = parser.parse_args()
    if args.shuffles < 0:
        parser.error("--shuffles must be nonnegative")
    tracks = read_fragments(args.source)
    ct, cribs = read_cribs(DEFAULT_INPUT)
    split = next(j for j in range(1, len(cribs)) if cribs[j][0] != cribs[j - 1][0] + 1)
    positions = [p for p, _ in cribs]
    pairs = [(p, ct[i - 1]) for i, p in cribs]
    train, check = pairs[:split], pairs[split:]
    conventions = []
    for p, c, sign in product(ALPHABETS, ALPHABETS, (-1, 1)):
        ranks = [r for _, r in shifts(ct, cribs, ALPHABETS[p], ALPHABETS[c], sign)]
        print("Minimum training length with any breaks", p, c, sign, additive_minimum(ranks[:split]))
        conventions.append(ranks)
    for name, lengths in tracks.items():
        print(name, "groups", len(lengths), "marks", sum(lengths), "longest", max(lengths))
    for mode in ("whole", "span", "cycle"):
        score, additive = measure(tracks, positions, train, check, mode, len(ct), conventions)
        print_score(mode, score)
        print("Additive labelled training fits", sum(additive.values()),
              "compatible", sum(n for (_, _, ok), n in additive.items() if ok))
    local, _ = measure(tracks, positions[:split], train, [], "span", len(ct))
    print("Finite first-span only", local.placements, "placements,",
          sum(local.predictions.values()), "permutation training fits")
    print("Jointly compatible tracks and off-crib predictions after both cribs:",
          dict(Counter(compatible_tracks(tracks, ct, cribs, split))))
    for lengths in [(9,), (3, 3, 3)]:
        probe, _ = measure({"SOS": lengths}, positions, train, check, "cycle", len(ct))
        print_score(f"SOS sensitivity {lengths}", probe)
    if args.shuffles:
        calibration(tracks, positions, train, check, len(ct), score, args.shuffles)
    if args.plants:
        planted_controls(tracks, cribs, split)
    if args.exact_orders:
        no_multi_group_fit = Fraction(1)
        for name, lengths in tracks.items():
            valid, total = exact_reorderings(lengths, positions, train, check, len(ct))
            print("Group orders with any joint fit", name, valid, "of", total)
            if len(lengths) > 1:
                no_multi_group_fit *= Fraction(total - valid, total)
        print("Probability of no multi-group fit under independent shuffles:", no_multi_group_fit,
              float(no_multi_group_fit))


if __name__ == "__main__":
    main()
