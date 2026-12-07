"""Rerank complete one-swap neighborhoods of retained wheel readings lexically."""

import argparse
import heapq
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter

from english_model import DATA
from lexical_model import trained_model
from two_carry_controls import encode
from two_carry_wheels import decode


SOURCE = DATA / 'native-placement-deeper.json'


def neighbors(alphabets, observed):
    """Include the original and every single transposition of unobserved letters."""
    yield tuple(alphabets), None
    for side, alphabet in enumerate(alphabets):
        free = [i for i, c in enumerate(alphabet) if c not in observed[side]]
        for i, j in combinations(free, 2):
            rows = list(alphabets)
            letters = list(alphabet)
            letters[i], letters[j] = letters[j], letters[i]
            rows[side] = ''.join(letters)
            yield tuple(rows), (side, i, j)


def expand(trial, candidates, lexical):
    ciphertext, cribs, setting = trial['ciphertext'], trial['cribs'], trial['setting']
    observed = ({p for _, p in cribs}, {ciphertext[i-1] for i, _ in cribs})
    seen = set()
    top = []
    labelled = 0
    for parent, candidate in enumerate(candidates):
        for alphabets, move in neighbors(candidate['alphabets'], observed):
            labelled += 1
            text = decode(ciphertext, setting, alphabets)
            if encode(text, alphabets, setting) != ciphertext or any(text[i-1] != p for i, p in cribs):
                raise AssertionError('Neighbor violates ciphertext or crib constraints')
            if text in seen:
                continue
            seen.add(text)
            value = lexical.score(text)
            row = {'reading': text, 'alphabets': alphabets, 'lexical_score': value,
                   'parent_index': parent, 'move': move, 'placement': candidate['placement']}
            entry = value, text, row
            if len(top) < 10:
                heapq.heappush(top, entry)
            elif entry[:2] > top[0][:2]:
                heapq.heapreplace(top, entry)
    ordered = [row for _, _, row in sorted(top, key=lambda entry: entry[:2], reverse=True)]
    truth_score = lexical.score(trial['truth'])
    return {'parents': len(candidates), 'labelled_readings': labelled, 'distinct_readings': len(seen),
            'truth_present': trial['truth'] in seen, 'top_exact': ordered[0]['reading'] == trial['truth'],
            'truth_lexical_score': truth_score, 'top': ordered}


def run():
    source = json.loads(SOURCE.read_text())
    lexical = trained_model()
    results = []
    for trial in source['trials']:
        started = perf_counter()
        target = next(row for row in trial['candidates'] if row['placement'] == trial['true_placement'])
        oracle = expand(trial, [target], lexical)
        full = expand(trial, trial['candidates'], lexical)
        record = {'trial': trial['trial'], 'sample': trial['sample'], 'setting': trial['setting'],
                  'true_placement_only': oracle, 'all_placements': full,
                  'seconds': perf_counter() - started}
        results.append(record)
        print(trial['trial'], {key: full[key] for key in ('parents', 'labelled_readings', 'distinct_readings',
                                                        'truth_present', 'top_exact')}, flush=True)
    return {'source': str(SOURCE.relative_to(DATA.parent)), 'lexical_model': 'data/english-words.json',
            'moves': 'original and all single swaps within either unobserved-letter set', 'trials': results}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-readings', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_readings:
        args.save_readings.write_text(json.dumps(result, indent=2) + '\n')
