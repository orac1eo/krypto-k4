"""Measure alphabet ambiguity with the true wheel schedule supplied to the solver."""

from collections import Counter
from random import Random
from string import ascii_uppercase

from english_model import heldout_windows
from periods import DEFAULT_INPUT, read_cribs
from wheels import alphabet_for, decode


def encode(text, alphabet, parameters):
    """Advance two integer wheel counters independently of the search implementation."""
    q, offset, a, b, c = parameters
    fast, slow = c, 0
    result = []
    for i, letter in enumerate(text):
        if i and (i + offset) % q == 0:
            slow += b
        result.append(alphabet[(alphabet.index(letter) + fast + slow) % 26])
        fast += a
    return ''.join(result)


def benchmark():
    _, public = read_cribs(DEFAULT_INPUT)
    positions = [i for i, _ in public]
    totals = Counter()
    for trial, truth in enumerate(heldout_windows().values()):
        rng = Random(13000 + trial)
        alphabet = ''.join(rng.sample(ascii_uppercase, 26))
        q = trial + 2
        parameters = q, rng.randrange(q), rng.randrange(26), rng.randrange(26), rng.randrange(26)
        ciphertext = encode(truth, alphabet, parameters)
        observations = [(i - 1, truth[i - 1], ciphertext[i - 1]) for i in positions]
        first = [row for row in observations if row[0] < 40]
        fitted = alphabet_for(first, parameters)
        assert fitted is not None
        reading = decode(ciphertext, parameters, fitted)
        totals['first-fragment fit'] += 1
        totals['second-fragment exact from first completion'] += all(reading[i - 1] == truth[i - 1] for i in positions if i > 40)
        fitted = alphabet_for(observations, parameters)
        assert fitted is not None
        reading = decode(ciphertext, parameters, fitted)
        assert encode(reading, fitted, parameters) == ciphertext
        totals['joint fit'] += 1
        totals['exact full reading from joint completion'] += reading == truth
        totals['correct hidden letters'] += sum(a == b for i, (a, b) in enumerate(zip(reading, truth), 1) if i not in positions)
    return totals


if __name__ == '__main__':
    print(dict(benchmark()))
