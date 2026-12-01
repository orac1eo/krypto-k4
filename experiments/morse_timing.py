"""Fit restarted ciphers to finite strips rendered in Morse dot-time units."""

import argparse
import json
from collections import Counter
from itertools import product
from pathlib import Path
from random import Random
from string import ascii_uppercase

from interrupted_key import shifts
from morse_pulses import seam_rows, signal
from periods import ALPHABETS, DEFAULT_INPUT, read_cribs
from word_feedback import covers, observations, reset_constraints


def phase_ages(tape):
    """Return age since the last Morse character onset at each unit."""
    silence = 0
    age = -1
    phases = []
    for symbol in tape:
        if symbol != "_" and silence >= 3:
            age = -1
        age += 1
        phases.append(age)
        silence = silence + 1 if symbol == "_" else 0
    return phases


def timing_variants(groups, word_gaps):
    if not word_gaps:
        yield signal(groups)
        return
    marks = [signal([group]) for group in groups]
    for gaps in product(("___", "_______"), repeat=len(groups) - 1):
        yield marks[0] + "".join(gap + mark for gap, mark in zip(gaps, marks[1:]))


def placements(fragments, first, last, word_gaps=False):
    """(Fragment, direction, offset, phases) for a window covering [first, last]."""
    length = last - first + 1
    for name, groups in fragments:
        for tape in timing_variants(groups, word_gaps):
            if len(tape) < length:
                continue
            for direction, oriented in (("+", tape), ("-", tape[::-1])):
                phases = phase_ages(oriented)
                for offset in range(len(tape) - length + 1):
                    yield name, direction, offset, phases[offset:offset + length]


def permutation_fit(phases, ciphertext, training, target):
    """Return the frozen predictions and joint feasibility, or None on training failure."""
    direct = {}
    inverse = {}
    for phase, (pos, p) in zip(phases, training):
        c = ciphertext[pos - 1]
        if direct.get((phase, p), c) != c or inverse.get((phase, c), p) != p:
            return None
        direct[phase, p] = c
        inverse[phase, c] = p

    target_phases = phases[len(training):]
    predicted = {pos: inverse[phase, ciphertext[pos - 1]]
                 for phase, (pos, _) in zip(target_phases, target)
                 if (phase, ciphertext[pos - 1]) in inverse}
    for phase, (pos, p) in zip(target_phases, target):
        c = ciphertext[pos - 1]
        if direct.get((phase, p), c) != c or inverse.get((phase, c), p) != p:
            return predicted, False
        direct[phase, p] = c
        inverse[phase, c] = p
    return predicted, True


def additive_fit(phases, values, split):
    """Count frozen predictions, then check if the other phases can be filled."""
    key = {}
    for phase, value in zip(phases[:split], values[:split]):
        if key.setdefault(phase, value) != value:
            return None
    forecasts = [key[phase] == value for phase, value in zip(phases[split:], values[split:])
                 if phase in key]
    joint = all(key.setdefault(phase, value) == value
                for phase, value in zip(phases[split:], values[split:]))
    return sum(forecasts), len(forecasts), joint


def scan(fragments, ciphertext, training, target, first, last, arithmetic=True, word_gaps=False):
    tally = Counter()
    examples = {}
    known = training + target
    unknown = set(range(first, last + 1)) - {pos for pos, _ in known}
    possible = {pos: set() for pos in unknown}
    required = []
    if arithmetic:
        for p, c, sign in product(ALPHABETS.values(), ALPHABETS.values(), (-1, 1)):
            required.append([v for _, v in shifts(ciphertext, known, p, c, sign)])
    for name, direction, offset, window in placements(fragments, first, last, word_gaps):
        phases = [window[pos - first] for pos, _ in known]
        tally["windows"] += 1
        for values in required:
            fit = additive_fit(phases, values, len(training))
            if fit is not None:
                right, forecast, joint = fit
                tally["additive train"] += 1
                tally["additive joint"] += joint
                tally["all target forecast"] += forecast == len(target)
                tally["all forecasts correct"] += right == forecast
                tally["best correct"] = max(tally["best correct"], right)
                tally["fewest forecast"] = min(tally.get("fewest forecast", forecast), forecast)
        fit = permutation_fit(phases, ciphertext, training, target)
        if fit is None:
            continue
        predicted, joint = fit
        tally["permutation train"] += 1
        if joint:
            count = len(predicted)
            tally["permutation joint"] += 1
            tally[count] += 1
            examples.setdefault(count, (name, direction, offset, predicted))
            if arithmetic:
                inverse = {(phase, ciphertext[pos - 1]): p for phase, (pos, p) in zip(phases, known)}
                used = {(phase, p) for phase, (_, p) in zip(phases, known)}
                for pos in unknown:
                    age = window[pos - first]
                    cipher = ciphertext[pos - 1]
                    if (age, cipher) in inverse:
                        possible[pos].add(inverse[age, cipher])
                    else:
                        possible[pos].update(p for p in ascii_uppercase if (age, p) not in used)
    return tally, examples, possible


def feedback_settings(text, cribs, separation, parity=None):
    """Allow every set of starts satisfying only the spacing and optional parity."""
    survivors = {}
    for pname, cname in product(ALPHABETS, repeat=2):
        rows = observations(text, cribs, ALPHABETS[pname], ALPHABETS[cname], set())
        blocked, forced = reset_constraints(rows, set())
        forbidden = 0
        for i, row in enumerate(rows):
            if parity is not None and row[0] % 2 != parity:
                forbidden |= 1 << i
            for j in range(i):
                if row[0] - rows[j][0] < separation:
                    blocked[i] |= 1 << j
                    blocked[j] |= 1 << i
        for b, c in product(range(26), repeat=2):
            masks = [m for m in covers(rows, b, c, blocked, forced) if not m & forbidden]
            if masks:
                common = set(r[0] for r in rows)
                for mask in masks:
                    common.intersection_update(row[0] for i, row in enumerate(rows) if mask & (1 << i))
                survivors[pname, cname, b, c] = common
    return survivors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shuffles", type=int, default=99)
    args = parser.parse_args()
    if args.shuffles < 0:
        parser.error("--shuffles must be nonnegative")
    text, known = read_cribs(DEFAULT_INPUT)
    train = [(i, p) for i, p in known if i <= 34]
    target = known[len(train):]
    sources = Path(DEFAULT_INPUT).with_name("morse.json")
    rows = json.loads(sources.read_text())["fragments"]
    fragments = [(row["id"], row["groups"]) for row in rows]
    print("Timed strip lengths:", [(name, len(signal(groups))) for name, groups in fragments])
    for spacing in (2, 3, 4):
        print("Minimum spacing, feedback settings fitting training or both:",
              spacing, len(feedback_settings(text, train, spacing)),
              len(feedback_settings(text, known, spacing)))
    for parity in (0, 1):
        print("Common parity alone:", parity, feedback_settings(text, known, 1, parity))
    for bounds in ((1, len(text)), (train[0][0], target[-1][0])):
        actual, examples, possible = scan(fragments, text, train, target, *bounds)
        print("Span, counts, examples by number predicted:", bounds, dict(actual), examples)
        if not actual["windows"]:
            continue
        print("Unknown positions with restricted domains across joint permutations:",
              {pos: "".join(sorted(letters)) for pos, letters in possible.items() if len(letters) < 26})
        best = max(examples, default=-1)
        at_least = 0
        rng = Random(91297)
        for _ in range(args.shuffles):
            shuffled = [(name, rng.sample(groups, len(groups))) for name, groups in fragments]
            _, null_examples, _ = scan(shuffled, text, train, target, *bounds, arithmetic=False)
            at_least += max(null_examples, default=-1) >= best
        print("Shuffled sets with equal or higher joint prediction count:", at_least, args.shuffles)
    extended, _, possible = scan(fragments, text, train, target, 1, len(text), word_gaps=True)
    print("Full 97 positions with free 3- or 7-unit gaps:", dict(extended))
    print("Full-extent positions with restricted domains across fits:",
          {pos: "".join(sorted(letters)) for pos, letters in possible.items() if len(letters) < 26})
    joined = [(r["id"], r["groups"]) for r in seam_rows(rows)]
    totals, _, _ = scan(joined, text, train, target, 1, len(text))
    print("Two reconstructed rows, full 97, three-unit gaps:", dict(totals))


if __name__ == "__main__":
    main()
