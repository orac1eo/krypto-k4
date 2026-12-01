"""Fit the plaintext alphabet when a Gromark primer and cipher alphabet are given."""

import json
from dataclasses import dataclass
from itertools import combinations
from random import Random
from statistics import median
from string import ascii_uppercase
from timeit import repeat

from english_model import trigram_table
from gromark import chain
from periods import DEFAULT_INPUT, read_cribs


def oracle_slots(ciphertext, primer, cipher_alphabet):
    """Subtract the running digits to recover the plaintext ranks."""
    if len(cipher_alphabet) != 26 or set(cipher_alphabet) != set(ascii_uppercase):
        raise ValueError("The ciphertext alphabet must be a permutation of A through Z")
    if len(primer) != 5 or any(d not in range(10) for d in primer):
        raise ValueError("A primer requires five decimal digits")
    ranks = {c: i for i, c in enumerate(cipher_alphabet)}
    digits = chain(primer, len(ciphertext))
    return tuple((ranks[c] - d) % 26 for c, d in zip(ciphertext, digits))


def _fixed_labels(slots, cribs):
    labels = {}
    positions = set()
    for pos, letter in cribs:
        if not 1 <= pos <= len(slots) or len(letter) != 1 or letter not in ascii_uppercase:
            raise ValueError("Cribs require one-based positions and uppercase letters")
        slot = slots[pos - 1]
        label = ord(letter) - ord("A")
        if labels.setdefault(slot, label) != label:
            raise ValueError("One plaintext rank has incompatible crib letters")
        positions.add(pos - 1)
    if len(set(labels.values())) != len(labels):
        raise ValueError("Two plaintext ranks have the same crib letter")
    return labels, positions


def _scored_starts(size, known):
    return [i for i in range(size - 2) if any(j not in known for j in range(i, i + 3))]


def _swap_effects(triples, free):
    # A trigram index is linear in its three letter codes with place values
    # 676, 26 and 1. Precompute the coefficient of each candidate exchange.
    places = [{} for _ in range(26)]
    for i, triple in enumerate(triples):
        for slot, place in zip(triple, (676, 26, 1)):
            places[slot][i] = places[slot].get(i, 0) + place
    moves = []
    for a, b in combinations(free, 2):
        starts = sorted(places[a].keys() | places[b].keys())
        if starts:
            effects = [(i, places[a].get(i, 0) - places[b].get(i, 0)) for i in starts]
            moves.append((a, b, effects))
    return moves


def _indices(triples, labels):
    return [(labels[a] * 26 + labels[b]) * 26 + labels[c] for a, b, c in triples]


def _gain(weights, indices, effects, step):
    gain = 0
    for i, coefficient in effects:
        old = indices[i]
        gain += weights[old + coefficient * step] - weights[old]
    return gain


@dataclass(frozen=True)
class SearchResult:
    plaintext: str
    score: int
    evaluations: int
    restarts: int


@dataclass(frozen=True)
class TruthSwap:
    left: str
    right: str
    gain: int
    changed: int


def better_truth_swaps(plaintext, cribs, weights):
    """Find crib-preserving letter exchanges scoring above a known answer."""
    cribs = tuple(cribs)
    if any(c not in ascii_uppercase for c in plaintext) or len(weights) != 26 ** 3:
        raise ValueError("Expected uppercase plaintext and a dense trigram table")
    if any(not 1 <= pos <= len(plaintext) or plaintext[pos - 1] != c for pos, c in cribs):
        raise ValueError("The known answer must agree with its cribs")
    starts = _scored_starts(len(plaintext), {pos - 1 for pos, _ in cribs})
    movable = sorted(set(ascii_uppercase) - {c for _, c in cribs})

    def score(candidate):
        letters = [ord(c) - 65 for c in candidate]
        return sum(weights[(letters[i] * 26 + letters[i + 1]) * 26 + letters[i + 2]]
                   for i in starts)

    truth = score(plaintext)
    winners = []
    for a, b in combinations(movable, 2):
        changed = plaintext.count(a) + plaintext.count(b)
        if changed:
            candidate = plaintext.translate(str.maketrans(a + b, b + a))
            gain = score(candidate) - truth
            if gain > 0:
                winners.append(TruthSwap(a, b, gain, changed))
    return winners


def recover_slots(slots, cribs, weights, *, seed=0, budget=12_000):
    """Maximize the trigram score by random restarts and steepest improving swaps.

    Each counted evaluation scores one pair of unfixed ranks. A partial final
    sweep contributes its best neighbor. The objective includes every trigram
    overlapping at least one unprovided position, with A=0 and Z=25.
    """
    if len(weights) != 26 ** 3 or not isinstance(budget, int) or budget < 0:
        raise ValueError("Expected a dense trigram table and a nonnegative integer budget")
    if any(slot not in range(26) for slot in slots):
        raise ValueError("Plaintext ranks must lie between 0 and 25")
    fixed, known = _fixed_labels(slots, cribs)
    free = [k for k in range(26) if k not in fixed]
    available = sorted(set(range(26)) - set(fixed.values()))
    triples = [slots[i:i + 3] for i in _scored_starts(len(slots), known)]
    moves = _swap_effects(triples, free)
    rng = Random(seed)
    best_score = None
    starts = evaluated = 0
    while True:
        labels = list(range(26))
        rng.shuffle(available)
        for slot, value in fixed.items():
            labels[slot] = value
        for slot, value in zip(free, available):
            labels[slot] = value
        indices = _indices(triples, labels)
        score = sum(weights[i] for i in indices)
        starts += 1
        while evaluated < budget and moves:
            best_gain = 0
            for a, b, effects in moves:
                gain = _gain(weights, indices, effects, labels[b] - labels[a])
                evaluated += 1
                if gain > best_gain:
                    best_gain = gain
                    chosen = a, b, effects
                if evaluated == budget:
                    break
            if best_gain == 0:
                break
            a, b, effects = chosen
            step = labels[b] - labels[a]
            for i, coefficient in effects:
                indices[i] += coefficient * step
            labels[a], labels[b] = labels[b], labels[a]
            score += best_gain
        if best_score is None or score > best_score:
            best_score = score
            plaintext = "".join(ascii_uppercase[labels[k]] for k in slots)
        if evaluated == budget or not moves:
            return SearchResult(plaintext, best_score, evaluated, starts)


def benchmark_swaps():
    """Time one complete neighborhood on a K3 passage at the K4 crib positions."""
    record = json.loads(DEFAULT_INPUT.with_name("k3.json").read_text(encoding="ascii"))
    slots = [ascii_uppercase.index(c) for c in record["plaintext"][:97]]
    _, cribs = read_cribs(DEFAULT_INPUT)
    known = {pos - 1 for pos, _ in cribs}
    free = sorted(set(range(26)) - {slots[i] for i in known})
    triples = [slots[i:i + 3] for i in _scored_starts(len(slots), known)]
    moves = _swap_effects(triples, free)
    labels = list(range(26))
    Random(202605).shuffle(labels)
    weights = trigram_table()
    indices = _indices(triples, labels)
    score = sum(weights[i] for i in indices)

    def full():
        scores = []
        for a, b, _ in moves:
            labels[a], labels[b] = labels[b], labels[a]
            scores.append(sum(weights[(labels[x] * 26 + labels[y]) * 26 + labels[z]]
                              for x, y, z in triples))
            labels[a], labels[b] = labels[b], labels[a]
        return scores

    def incremental():
        return [score + _gain(weights, indices, effects, labels[b] - labels[a])
                for a, b, effects in moves]

    if full() != incremental():
        raise AssertionError("Neighbor scores differ between kernels")
    print(f"{len(moves)} neighbors, {len(triples)} scored trigrams")
    for name, kernel in (("full rescore", full), ("affected trigrams", incremental)):
        seconds = median(repeat(kernel, number=100, repeat=5)) / 100
        print(f"{name}: {seconds * 1_000:.3f} ms/sweep")


if __name__ == "__main__":
    benchmark_swaps()
