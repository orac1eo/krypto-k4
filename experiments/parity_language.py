"""Does the parity trace outside the K4 cribs resemble a binary projection of English?"""

from functools import lru_cache
from itertools import combinations, groupby
from math import exp, log
from random import Random
from string import ascii_uppercase

from english_model import heldout_windows, trigram_counts
from parity_transfer import bit
from periods import DEFAULT_INPUT, read_cribs


def partitions(named):
    free = sorted(set(ascii_uppercase) - named.keys())
    for odd in combinations(free, 13 - sum(named.values())):
        odd = set(odd)
        yield tuple(named[c] if c in named else int(c in odd) for c in ascii_uppercase)


def binary_table(partition, counts):
    totals = [0] * 8
    for a, b, c, n in counts:
        totals[4 * partition[a] + 2 * partition[b] + partition[c]] += n
    return tuple(log((n + 0.5) / (totals[i & ~1] + totals[i | 1] + 1))
                 for i, n in enumerate(totals))


def features(runs):
    counts = [0] * 8
    for run in runs:
        for a, b, c in zip(run, run[1:], run[2:]):
            counts[4 * a + 2 * b + c] += 1
    return tuple(counts)


def shuffle_rank(runs, score, rng, draws=199):
    observed = score(features(runs))
    equal_or_better = 0
    for _ in range(draws):
        # The two starting bits are conditioned on by the trigram score.
        # Preserve them and the number of ones within each hidden run.
        shuffled = [r[:2] + rng.sample(r[2:], len(r) - 2) for r in runs]
        equal_or_better += score(features(shuffled)) >= observed
    return equal_or_better


def main():
    text, cribs = read_cribs(DEFAULT_INPUT)
    named = {}
    for i, p in cribs:
        if named.setdefault(p, bit(text, i)) != bit(text, i):
            raise ValueError("The cribs contradict a fixed binary partition")
    known = {i for i, _ in cribs}
    hidden = [list(group) for hide, group in groupby(range(1, len(text) + 1), key=lambda i: i not in known)
              if hide]
    fits = list(partitions(named))
    counts = [(idx // 26, idx % 26, c, n) for idx, row in enumerate(trigram_counts())
              for c, n in enumerate(row) if n]
    tables = [binary_table(fit, counts) for fit in fits]

    @lru_cache(maxsize=4096)
    def score(observations):
        # Marginalize likelihood over one fixed partition per message.
        values = [sum(a * b for a, b in zip(table, observations)) for table in tables]
        best = max(values)
        return best + log(sum(exp(v - best) for v in values) / len(values))

    runs = [[bit(text, i) for i in block] for block in hidden]
    print("Balanced partitions:", len(tables), "hidden trigrams:", sum(features(runs)))
    print("K4 shuffles with equal or greater English score, out of 199:",
          shuffle_rank(runs, score, Random(732181)))
    results = []
    for trial, (name, passage) in enumerate(heldout_windows().items()):
        rng = Random(715000 + trial)
        truth = rng.choice(fits)
        runs = [[truth[ord(passage[i - 1]) - 65] for i in block] for block in hidden]
        rank = shuffle_rank(runs, score, rng)
        print(name, rank)
        results.append(rank)
    print("Planted English traces in upper 5%:", sum(r < 10 for r in results), "of", len(results))


if __name__ == "__main__":
    main()
