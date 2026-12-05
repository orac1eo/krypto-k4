"""Train fixed-smoothed conditional fourgrams on the existing training corpus."""

import argparse
import hashlib
import json
import math
from functools import lru_cache
from pathlib import Path
from random import Random
from string import ascii_uppercase
from zipfile import ZipFile

from english_model import ARCHIVE_SHA256, DATA, TRAIN, archive_letters, heldout_windows, trigram_table
from periods import DEFAULT_INPUT, read_cribs
from gromark_search import _scored_starts
from language_controls import score as trigram_score


COUNTS = DATA / 'english-fourgrams.txt'


@lru_cache(maxsize=1)
def fourgram_counts():
    return tuple(tuple(int(value) for value in row.split())
                 for row in COUNTS.read_text(encoding='ascii').splitlines())


@lru_cache(maxsize=1)
def fourgram_table():
    weights = []
    for counts in fourgram_counts():
        denominator = sum(counts) + 13
        weights.extend(round(1000 * math.log((count + 0.5) / denominator)) for count in counts)
    return tuple(weights)


def score(text, known_positions):
    """Score four-letter windows touching a hidden zero-based plaintext position."""
    letters = [ord(c) - 65 for c in text]
    table = fourgram_table()
    return sum(table[((letters[i]*26 + letters[i+1])*26 + letters[i+2])*26 + letters[i+3]]
               for i in range(len(text) - 3)
               if any(j not in known_positions for j in range(i, i+4)))


def rebuild(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError('Unexpected archive SHA-256')
    counts = [0] * 26**4
    with ZipFile(path) as archive:
        for work in TRAIN:
            letters = archive_letters(archive, work)
            for a, b, c, d in zip(letters, letters[1:], letters[2:], letters[3:]):
                counts[(((a-65)*26 + b-65)*26 + c-65)*26 + d-65] += 1
    with COUNTS.open('w', encoding='ascii', newline='\n') as output:
        for i in range(0, len(counts), 26):
            print(*counts[i:i+26], file=output)
    fourgram_counts.cache_clear()
    fourgram_table.cache_clear()
    return sum(counts)


def corruption_controls():
    _, cribs = read_cribs(DEFAULT_INPUT)
    known = {i-1 for i, _ in cribs}
    hidden = [i for i in range(97) if i not in known]
    results = []
    for trial, (name, truth) in enumerate(list(heldout_windows().items())[4:]):
        rng = Random(19013 + trial)
        damaged = list(truth)
        position = rng.choice(hidden)
        alternatives = [letter for letter in ascii_uppercase if letter != truth[position]]
        damaged[position] = rng.choice(alternatives)
        shuffled = list(truth)
        for target, source in zip(hidden, rng.sample(hidden, len(hidden))):
            shuffled[target] = truth[source]
        results.append({'sample': name, 'changed_position': position + 1,
                        'truth': score(truth, known), 'one_change': score(''.join(damaged), known),
                        'hidden_shuffle': score(''.join(shuffled), known),
                        'trigram_scores': {name: trigram_score(text, _scored_starts(len(text), known), trigram_table())
                                           for name, text in (('truth', truth), ('one_change', ''.join(damaged)),
                                                              ('hidden_shuffle', ''.join(shuffled)))}})
    return results


def recovery_comparisons():
    record = json.loads((DATA / 'two-carry-control-readings.json').read_text())
    results = []
    for trial in record['trials']:
        known = {i-1 for i, _ in trial['cribs']}
        truth = score(trial['truth'], known)
        for arm in trial['arms']:
            candidate = score(arm['reading'], known)
            results.append({'trial': trial['trial'], 'arm': arm['name'], 'truth': truth,
                            'candidate': candidate, 'candidate_minus_truth': candidate - truth})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, help='regenerate counts from the pinned archive')
    args = parser.parse_args()
    if args.archive:
        print('Training observations:', rebuild(args.archive))
    print(json.dumps({'recovery': recovery_comparisons(), 'corruption': corruption_controls()}, indent=2))


if __name__ == '__main__':
    main()
