"""Marginal likelihood of the public K4 crib ciphertext under three Morse-selected tables."""

import json
from collections import defaultdict
from math import fsum

from english_model import trigram_counts
from morse_pulses import signal
from morse_selectors import LETTERS, STATES
from periods import DEFAULT_INPUT, read_cribs


class MorseTraffic:
    """Independent Morse letters observed at a uniformly sampled unit of time."""

    def __init__(self, groups, weights, word_gap=0):
        if len(groups) != len(weights) or not 0 <= word_gap <= 1:
            raise ValueError("Provide one weight per Morse letter and a gap probability in [0, 1]")
        total = sum(weights)
        if total <= 0 or any(w < 0 for w in weights):
            raise ValueError("Letter weights must be nonnegative with positive sum")
        self.starts = defaultdict(float)
        for group, weight in zip(groups, weights):
            for gap, prob in ((3, 1 - word_gap), (7, word_gap)):
                if prob and weight:
                    self.starts[signal([group]) + "_" * gap] += prob * weight / total

        duration = fsum(len(tile) * prob for tile, prob in self.starts.items())
        self.stationary = defaultdict(float)
        for tile, prob in self.starts.items():
            for i in range(len(tile)):
                self.stationary[tile[i:]] += prob / duration

    def step(self, dist, observed=None):
        """Consume one unit, keeping the mass of paths matching the observation."""
        after = defaultdict(float)
        restart = 0.0
        for suffix, mass in dist.items():
            if observed is None or observed == suffix[0]:
                if len(suffix) == 1:
                    restart += mass
                else:
                    after[suffix[1:]] += mass
        if restart:
            for tile, prob in self.starts.items():
                after[tile] += restart * prob
        return after


def next_ratio(table, plain, cipher, size):
    """Factor relative to a fresh uniform ciphertext letter, or zero on conflict."""
    if plain in table:
        return size if table[plain] == cipher else 0
    if cipher in table.values():
        return 0
    return size / (size - len(table))


def traffic_ratio(traffic, observations, size=26):
    """Sum the key likelihood ratio over the stationary law of the signal."""
    if not observations:
        return 1.0
    tables = {state: {} for state in STATES}

    def visit(index, dist):
        if index == len(observations):
            return fsum(dist.values())
        pos, plain, cipher = observations[index]
        if index:
            gap = pos - observations[index - 1][0] - 1
            if gap < 0:
                raise ValueError("Observation positions must increase")
            for _ in range(gap):
                dist = traffic.step(dist)
        mass = []
        for state, table in tables.items():
            factor = next_ratio(table, plain, cipher, size)
            if not factor:
                continue
            after = traffic.step(dist, state)
            if after:
                new = plain not in table
                table[plain] = cipher
                mass.append(factor * visit(index + 1, after))
                if new:
                    del table[plain]
        return fsum(mass)

    return visit(0, traffic.stationary)


def finite_ratio(tapes, length, observations):
    """Average over all complete message-length windows in the given finite tapes."""
    terms = []
    for tape in tapes:
        for offset in range(len(tape) - length + 1):
            tables = {s: {} for s in STATES}
            ratio = 1
            for pos, plain, cipher in observations:
                table = tables[tape[offset + pos - 1]]
                ratio *= next_ratio(table, plain, cipher, 26)
                if not ratio:
                    break
                table[plain] = cipher
            terms.append(ratio)
    if not terms:
        raise ValueError("No tape covers the message")
    return fsum(terms) / len(terms)


def orientation_ratio(models, observations):
    # One fair orientation choice for the entire message.
    return fsum(traffic_ratio(m, observations) for m in models) / len(models)


def main():
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    obs = [(pos, p, ciphertext[pos - 1]) for pos, p in cribs]
    split, = [i for i in range(1, len(obs)) if obs[i][0] > obs[i - 1][0] + 1]
    sets = (obs[:split], obs[split:], obs)
    frequencies = [sum(column) for column in zip(*trigram_counts())]
    print("Source | first LR, second LR, joint LR, second given first LR, joint / independent fragments")

    def report(label, ratios):
        first, second, joint = ratios
        print(label, *(f"{x:.8g}" for x in (first, second, joint, joint / first,
                                              joint / (first * second))))

    orientations = (LETTERS, [g[::-1] for g in LETTERS])
    for label, weights in (("uniform", [1] * 26), ("training unigrams", frequencies)):
        for gap in (0, 0.2):
            models = [MorseTraffic(groups, weights, gap) for groups in orientations]
            ratios = [orientation_ratio(models, block) for block in sets]
            report(f"{label}, word gap {gap:g}", ratios)

    k3 = json.loads(DEFAULT_INPUT.with_name("k3.json").read_text())["plaintext"]
    tape = signal([LETTERS[ord(p) - 65] for p in k3])
    report("finite K3", [finite_ratio((tape, tape[::-1]), len(ciphertext), block)
                         for block in sets])
    baseline = [MorseTraffic(groups, [1] * 26) for groups in orientations]
    print("Position, plaintext, ciphertext, incremental LR for uniform Morse and finite K3")
    for end in range(split, len(obs) + 1):
        prefix = obs[:end]
        current = (orientation_ratio(baseline, prefix),
                   finite_ratio((tape, tape[::-1]), len(ciphertext), prefix))
        if end > split:
            print(*prefix[-1], *(f"{a / b:.5g}" for a, b in zip(current, previous)))
        previous = current


if __name__ == "__main__":
    main()
