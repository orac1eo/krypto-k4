"""Audit a lexical ranking with Decimal arithmetic and literal length summation."""

from collections import Counter
from decimal import Decimal, localcontext
import hashlib
import json

from english_model import DATA


def scores(counts, texts, precision=80):
    """Recompute stationary word probabilities without the optimized trie recurrence."""
    prefixes, suffixes = Counter(), Counter()
    for word, count in counts.items():
        for length in range(1, len(word) + 1):
            prefixes[word[:length]] += count
            suffixes[word[-length:]] += count
    with localcontext() as context:
        context.prec = precision
        total = Decimal(sum(counts.values()))
        mean = Decimal(sum(len(word) * count for word, count in counts.items())) / total
        stop = 1 / mean
        continuation = 1 - stop
        escape = Decimal('0.01')
        lexical = (1 - escape) / total
        answers = []
        for text in texts:
            size = len(text)
            tail = [Decimal(0)] + [escape * continuation ** (length - 1) / Decimal(26) ** length
                                   for length in range(1, size + 1)]
            boundary = [Decimal(0)] * size + [Decimal(1)]
            for start in range(size - 1, -1, -1):
                remaining = size - start
                boundary[start] = lexical * prefixes[text[start:]] + tail[remaining]
                for length in range(1, remaining):
                    token = lexical * counts.get(text[start:start + length], 0) + stop * tail[length]
                    boundary[start] += token * boundary[start + length]
            probability = sum((lexical * suffixes[text[:length]] + tail[length]) * boundary[length]
                              for length in range(1, size + 1)) / mean
            for word, count in counts.items():
                for offset in range(len(word) - size):
                    if word[offset:offset + size] == text:
                        probability += lexical * count / mean
            probability += escape * continuation ** size / (Decimal(26) ** size * stop * mean)
            answers.append(probability.ln())
        return answers


def main():
    fixture = DATA / 'english-words.json'
    counts = json.loads(fixture.read_text())['counts']
    recovery = json.loads((DATA / 'fourgram-recovery-readings.json').read_text())
    refinement = json.loads((DATA / 'lexical-refinement.json').read_text())
    truth = next(row['truth'] for row in recovery['trials'] if row['trial'] == 10)
    row = next(row for row in refinement['disclosed_rank_diagnostics'] if row['trial'] == 10)
    candidate = row['endpoints'][0]['reading']
    print('Word fixture SHA-256:', hashlib.sha256(fixture.read_bytes()).hexdigest())
    print('Truth:', truth)
    print('Candidate:', candidate)
    print('Changed positions:', [(i, a, b) for i, (a, b) in enumerate(zip(truth, candidate), 1) if a != b])
    for precision in (50, 80):
        actual, wrong = scores(counts, (truth, candidate), precision)
        with localcontext() as context:
            context.prec = precision
            print('Precision:', precision)
            print('Truth log probability:', actual)
            print('Candidate log probability:', wrong)
            print('Candidate minus truth:', wrong - actual)
            print('Candidate probability / truth probability:', (wrong - actual).exp())


if __name__ == '__main__':
    main()
