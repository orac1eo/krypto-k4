"""Known-answer tests at K4 length and crib coverage, using fixed search bounds."""

import json
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from random import Random
from string import ascii_uppercase

from crib_coverage import missing_phases, smallest_supplement
from periods import ALPHABETS, DEFAULT_INPUT, read_cribs
from substitution_routes import worksheet_routes


@dataclass(frozen=True)
class Model:
    destinations: tuple  # Ciphertext index for each zero-based plaintext index.
    shift_first: bool
    period: int
    plain_alphabet: str
    cipher_alphabet: str
    sign: int  # Required shift equals cipher + sign * plain, modulo 26.

    def phase(self, i):
        return (i if self.shift_first else self.destinations[i]) % self.period


def search_models():
    for _, route in worksheet_routes(97):
        for order, p, plain, cipher, sign in product(
            (True, False), (8, 10), ALPHABETS.values(), ALPHABETS.values(), (-1, 1)
        ):
            yield Model(tuple(route), order, p, plain, cipher, sign)


def encrypt(plaintext, model, key):
    out = [""] * len(plaintext)
    for i, char in enumerate(plaintext):
        shift = key[model.phase(i)]
        index = shift - model.sign * model.plain_alphabet.index(char)
        out[model.destinations[i]] = model.cipher_alphabet[index % 26]
    return "".join(out)


@lru_cache(maxsize=208)
def substitution(plain, cipher, sign, shift):
    return "".join(cipher[(shift - sign * plain.index(c)) % 26] for c in ascii_uppercase)


def signature(model, key):
    tables = tuple(substitution(model.plain_alphabet, model.cipher_alphabet, model.sign, k)
                   for k in key)
    return model.destinations, tuple(tables[model.phase(i)] for i in range(len(model.destinations)))


@dataclass
class Recovery:
    fits: int
    partial: bool
    signatures: set

    @property
    def unique(self):
        if not self.partial and len(self.signatures) == 1:
            return next(iter(self.signatures))
        return None

    @property
    def status(self):
        if self.unique is not None:
            return "unique"
        return "ambiguous" if self.fits else "no fit"


def recover(ciphertext, cribs, models):
    """Find all transformations consistent with the public inputs and catalogue."""
    fits = 0
    partial = False
    signatures = set()
    for model in models:
        key = [None] * model.period
        for pos, char in cribs:
            i = pos - 1
            c = ciphertext[model.destinations[i]]
            shift = (model.cipher_alphabet.index(c) + model.sign * model.plain_alphabet.index(char)) % 26
            phase = model.phase(i)
            if key[phase] is not None and key[phase] != shift:
                break
            key[phase] = shift
        else:
            fits += 1
            if None in key:
                # The free phase occurs somewhere in this 97-letter message.
                partial = True
            else:
                signatures.add(signature(model, key))
    return Recovery(fits, partial, signatures)


def decrypt(ciphertext, mapping):
    destinations, tables = mapping
    return "".join(ascii_uppercase[t.index(ciphertext[j])] for j, t in zip(destinations, tables))


def score_trial(counts, result, ciphertext, plain, truth):
    counts[result.status] += 1
    counts["at least one unconstrained key phase"] += int(result.partial)
    counts["multiple fully specified maps"] += int(len(result.signatures) > 1)
    mapping = result.unique
    if mapping is None:
        return
    decoded = decrypt(ciphertext, mapping)
    counts["unique with parameter aliases"] += int(result.fits > 1)
    counts["exact mechanism"] += int(mapping == truth)
    counts["exact plaintext"] += int(decoded == plain)
    counts["only position 1 wrong"] += int(decoded[1:] == plain[1:] and decoded[0] != plain[0])


def benchmark():
    rng = Random(20261203)
    models = tuple(search_models())
    k4, cribs = read_cribs(DEFAULT_INPUT)
    layouts = missing_phases(len(k4), {i for i, _ in cribs})
    supplement = smallest_supplement(layouts)
    carrier = json.loads(DEFAULT_INPUT.with_name("k3.json").read_text(encoding="utf-8"))["plaintext"]
    clean = {"in family": (), "add position 21": (21,), "add minimum supplement": supplement}
    counts = {label: Counter() for label in (*clean, "local fault")}
    for _, route in worksheet_routes(97):
        for shift_first, period in product((True, False), (8, 10)):
            model = Model(tuple(route), shift_first, period,
                          rng.choice(tuple(ALPHABETS.values())), rng.choice(tuple(ALPHABETS.values())),
                          rng.choice((-1, 1)))
            key = tuple(rng.randrange(26) for _ in range(period))
            start = rng.randrange(len(carrier) - 97 + 1)
            letters = list(carrier[start:start + 97])
            for pos, char in cribs:
                letters[pos - 1] = char
            plain = "".join(letters)
            ciphertext = encrypt(plain, model, key)
            truth = signature(model, key)
            for label, positions in clean.items():
                clues = cribs + [(i, plain[i - 1]) for i in positions]
                result = recover(ciphertext, clues, models)
                score_trial(counts[label], result, ciphertext, plain, truth)

            # Advance the shift once more at plaintext position 1, outside both cribs.
            j = route[0]
            alphabet = model.cipher_alphabet
            replacement = alphabet[(alphabet.index(ciphertext[j]) + 1) % 26]
            changed = ciphertext[:j] + replacement + ciphertext[j + 1:]
            tables = list(truth[1])
            tables[0] = substitution(model.plain_alphabet, alphabet, model.sign,
                                     (key[model.phase(0)] + 1) % 26)
            result = recover(changed, cribs, models)
            score_trial(counts["local fault"], result, changed, plain, (truth[0], tuple(tables)))

    print("Labelled model configurations:", len(models))
    print("Minimum supplement (simulated clues):", supplement)
    for condition, group in counts.items():
        print(condition)
        for label in ("unique", "ambiguous", "no fit", "unique with parameter aliases",
                      "at least one unconstrained key phase", "multiple fully specified maps",
                      "exact mechanism", "exact plaintext", "only position 1 wrong"):
            print(f"  {label}: {group[label]}")
    result = recover(k4, cribs, models)
    print(f"K4 with its published cribs: {result.status} ({result.fits} fitting configurations)")


if __name__ == "__main__":
    benchmark()
