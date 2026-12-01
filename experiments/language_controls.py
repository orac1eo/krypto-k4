"""Measure hidden-letter recovery with the true primer and cipher alphabet supplied."""

from collections import Counter
from dataclasses import dataclass
from random import Random
from string import ascii_uppercase

from english_model import frequency_order, heldout_windows, trigram_table
from gromark import chain
from gromark_search import better_truth_swaps, oracle_slots, recover_slots
from periods import DEFAULT_INPUT, read_cribs


def overlay(text, cribs):
    letters = list(text)
    for pos, ch in cribs:
        letters[pos - 1] = ch
    return "".join(letters)


@dataclass
class Trial:
    number: int
    name: str
    style: str
    arm: str
    truth: str
    ciphertext: str
    cribs: list
    primer: tuple
    cipher_alphabet: str


def controls():
    _, cribs = read_cribs(DEFAULT_INPUT)
    known = {pos for pos, _ in cribs}
    hidden = [i for i in range(97) if i + 1 not in known]
    for trial, (name, passage) in enumerate(heldout_windows().items()):
        rng = Random(817_000 + trial)
        primer = tuple(rng.randrange(10) for _ in range(5))
        p, c = ("".join(rng.sample(ascii_uppercase, 26)) for _ in range(2))
        order = rng.sample(hidden, len(hidden))
        for style, text in (("natural", passage), ("K4 cribs", overlay(passage, cribs))):
            revealed = [(pos, text[pos - 1]) for pos, _ in cribs]
            shuffled = list(text)
            for target, source in zip(hidden, order):
                shuffled[target] = text[source]
            for arm, truth in (("English", text), ("shuffled", "".join(shuffled))):
                cipher = "".join(c[(p.index(ch) + d) % 26]
                                 for ch, d in zip(truth, chain(primer, len(truth))))
                yield Trial(trial, name, style, arm, truth, cipher, revealed, primer, c)


def frequency_reading(slots, cribs):
    labels = {slots[pos - 1]: ch for pos, ch in cribs}
    counts = Counter(slots)
    free = sorted(counts.keys() - labels.keys(), key=lambda s: (-counts[s], s))
    available = [ch for ch in frequency_order() if ch not in labels.values()]
    labels.update(zip(free, available))
    return "".join(labels[s] for s in slots)


def score(text, starts, weights):
    letters = [ord(c) - 65 for c in text]
    return sum(weights[(letters[i] * 26 + letters[i + 1]) * 26 + letters[i + 2]]
               for i in starts)


def measure(slots, cribs, truth, seed):
    weights = trigram_table()
    known = {i - 1 for i, _ in cribs}
    hidden = set(range(len(truth))) - known
    fixed_ranks = {slots[i] for i in known}
    free = [i for i in hidden if slots[i] not in fixed_ranks]
    overlaps = [i for i in range(len(truth) - 2) if not known.issuperset(range(i, i + 3))]
    outside = [i for i in overlaps if known.isdisjoint(range(i, i + 3))]
    fit = recover_slots(slots, cribs, weights, seed=seed, budget=12_000)
    if score(fit.plaintext, overlaps, weights) != fit.score:
        raise AssertionError("Incremental score differs from a full rescore")
    base = frequency_reading(slots, cribs)
    gain = fit.score - score(truth, overlaps, weights)
    swaps = better_truth_swaps(truth, cribs, weights)
    return Counter(
        cases=1, evaluations=fit.evaluations, hidden=len(hidden), free=len(free),
        free_correct=sum(truth[i] == fit.plaintext[i] for i in free),
        frequency_correct=sum(truth[i] == base[i] for i in free),
        hidden_correct=sum(truth[i] == fit.plaintext[i] for i in hidden),
        exact=int(fit.plaintext == truth), above_truth=int(gain > 0),
        below_truth=int(gain < 0), wrong_tie=int(gain == 0 and fit.plaintext != truth),
        better_swap=int(bool(swaps)), superior_neighbors=len(swaps),
        outside_score=score(fit.plaintext, outside, weights),
    )


def main():
    totals = {}
    english = {}
    for case in controls():
        slots = oracle_slots(case.ciphertext, case.primer, case.cipher_alphabet)
        stats = measure(slots, case.cribs, case.truth, 531_000 + case.number)
        group = totals.setdefault((case.style, case.arm), Counter())
        group.update(stats)
        if case.arm == "English":
            english[case.style, case.name] = stats["outside_score"]
        elif stats["outside_score"] < english[case.style, case.name]:
            group["English_scores_higher_in_pair"] += 1
        print(case.style, case.arm, case.name, "free letters correct",
              f"{stats['free_correct']}/{stats['free']}", "exact", stats["exact"])
    for condition, stats in totals.items():
        print(condition, dict(sorted(stats.items())))


if __name__ == "__main__":
    main()
