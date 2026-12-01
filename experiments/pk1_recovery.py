"""Recover 97-letter PK1 windows with one crib for fitting and one for validation."""

import hashlib
import json
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from random import Random

from periods import ALPHABETS, DEFAULT_INPUT


def recover(ciphertext, training, validation, alphabets):
    """Return the distinct full predictions keyed by text, with their parameter sets.

    Positions are one-based. A period must be completely sampled by the
    training crib. No guesses are made for an unobserved shift.
    """
    predictions = defaultdict(list)
    for plain, cipher, sign in product(alphabets, alphabets, (-1, 1)):
        numbers = [cipher.index(c) for c in ciphertext]
        observations = [(i - 1, (numbers[i - 1] + sign * plain.index(p)) % 26)
                        for i, p in training]
        for period in range(1, len(training) + 1):
            key = [None] * period
            for i, shift in observations:
                phase = i % period
                if key[phase] is not None and key[phase] != shift:
                    break
                key[phase] = shift
            else:
                if None in key:
                    continue
                text = "".join(plain[sign * (key[j % period] - c) % 26]
                               for j, c in enumerate(numbers))
                if all(text[i - 1] == p for i, p in validation):
                    predictions[text].append((plain, cipher, sign, tuple(key)))
    return predictions


def reference_plaintext(ciphertext, reference):
    alphabet = reference["alphabet"]
    keyword = reference["keyword"]
    plain = "".join(
        alphabet[(alphabet.index(c) - alphabet.index(keyword[i % len(keyword)])) % 26]
        for i, c in enumerate(ciphertext)
    )
    if hashlib.sha256(plain.encode("ascii")).hexdigest() != reference["plaintext_sha256"]:
        raise ValueError("PK1 reference plaintext digest does not match")
    return plain


def benchmark(record, spans, length):
    cipher = record["ciphertext"]
    reference = record["reference"]
    plain = reference_plaintext(cipher, reference)
    truth_alphabet, keyword = reference["alphabet"], reference["keyword"]
    alphabet_choices = tuple(ALPHABETS.values())
    rng = Random(20261202)
    scores = defaultdict(Counter)
    for start in range(len(cipher) - length + 1):
        window = cipher[start:start + length]
        truth = plain[start:start + length]
        training, validation = [
            [(i, truth[i - 1]) for i in range(first, first + size)] for first, size in spans
        ]
        shuffled = list(window)
        rng.shuffle(shuffled)
        # Position 50 lies between the two public K4 spans.
        changed = window[:49] + chr(65 + (ord(window[49]) - 65 + 1) % 26) + window[50:]
        cases = (
            ("unaltered", window, training, validation, alphabet_choices),
            ("swapped cribs", window, validation, training, alphabet_choices),
            ("ordinary alphabet only", window, training, validation, (ALPHABETS["A-Z"],)),
            ("shuffled", "".join(shuffled), training, validation, alphabet_choices),
            ("changed position 50", changed, training, validation, alphabet_choices),
        )
        for name, sample, train, validate, choices in cases:
            predictions = recover(sample, train, validate, choices)
            score = scores[name]
            if len(predictions) == 0:
                score["empty"] += 1
            elif len(predictions) > 1:
                score["tied"] += 1
            else:
                predicted, models = next(iter(predictions.items()))
                score["exact" if predicted == truth else "wrong"] += 1
                shifts = tuple(truth_alphabet.index(keyword[(start + j) % len(keyword)])
                               for j in range(len(keyword)))
                if models == [(truth_alphabet, truth_alphabet, -1, shifts)]:
                    score["unique reference model"] += 1
    return scores


def main():
    path = Path(__file__).resolve().parents[1] / "data" / "pk1.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    k4 = json.loads(DEFAULT_INPUT.read_text(encoding="utf-8"))
    spans = [(crib["start"], len(crib["text"])) for crib in k4["cribs"]]
    columns = ["exact", "wrong", "tied", "empty", "unique reference model"]
    print("case | " + " | ".join(columns))
    for name, score in benchmark(record, spans, len(k4["ciphertext"])).items():
        print(name, *(score[col] for col in columns), sep=" | ")


if __name__ == "__main__":
    main()
