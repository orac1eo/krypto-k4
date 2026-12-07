"""Deterministic lexical ascent over complete legal single-swap neighborhoods."""

import argparse
import json
from pathlib import Path

from english_model import DATA
from lexical_model import trained_model
from lexical_neighbors import neighbors
from two_carry_controls import encode
from two_carry_wheels import decode


def refine(ciphertext, cribs, setting, alphabets, lexical, max_steps=20):
    observed = ({p for _, p in cribs}, {ciphertext[i-1] for i, _ in cribs})
    cache = {}

    def evaluate(rows):
        text = decode(ciphertext, setting, rows)
        if text not in cache:
            cache[text] = lexical.score(text)
        return cache[text], text

    rows = tuple(alphabets)
    value, text = evaluate(rows)
    trajectory = [{'score': value, 'reading': text, 'move': None}]
    evaluated = 0
    stopped = 'step limit'
    for _ in range(max_steps):
        best = value, text, rows, None
        for candidate, move in neighbors(rows, observed):
            evaluated += 1
            candidate_value, candidate_text = evaluate(candidate)
            if candidate_value > best[0]:
                best = candidate_value, candidate_text, candidate, move
        if best[0] <= value:
            stopped = 'local optimum'
            break
        value, text, rows, move = best
        trajectory.append({'score': value, 'reading': text, 'move': move})
    if encode(text, rows, setting) != ciphertext or any(text[i-1] != p for i, p in cribs):
        raise AssertionError('Refinement violates ciphertext or crib constraints')
    if lexical.score(text) != value:
        raise AssertionError('Endpoint score failed independent recomputation')
    return {'reading': text, 'alphabets': rows, 'lexical_score': value,
            'accepted_steps': len(trajectory)-1, 'stop': stopped,
            'labelled_evaluations': evaluated, 'distinct_readings_scored': len(cache),
            'trajectory': trajectory}


def evaluate_trial(trial, candidates, lexical):
    endpoints = []
    known = {i-1 for i, _ in trial['cribs']}
    for parent, candidate in enumerate(candidates):
        result = refine(trial['ciphertext'], trial['cribs'], trial['setting'], candidate['alphabets'], lexical)
        result.update(parent_index=parent, exact=result['reading'] == trial['truth'],
                      hidden_correct=sum(a == b for i, (a, b) in enumerate(zip(trial['truth'], result['reading'])) if i not in known))
        endpoints.append(result)
    endpoints.sort(key=lambda row: row['lexical_score'], reverse=True)
    return {'trial': trial['trial'], 'sample': trial['sample'], 'setting': trial['setting'],
            'parents': len(candidates), 'truth_lexical_score': lexical.score(trial['truth']),
            'exact_endpoints': sum(row['exact'] for row in endpoints), 'endpoints': endpoints}


def run():
    lexical = trained_model()
    heldout = json.loads((DATA / 'placement-recovery-heldout.json').read_text())['trials'][0]
    placement_result = evaluate_trial(heldout, heldout['refined'], lexical)
    print('Placement finalists', placement_result['trial'], placement_result['exact_endpoints'],
          placement_result['endpoints'][0]['hidden_correct'], flush=True)
    controls = json.loads((DATA / 'fourgram-recovery-readings.json').read_text())['trials']
    diagnostics = []
    for trial in controls:
        candidate = next(row for row in trial['arms'] if row['name'] == 'true crib ranks')
        result = evaluate_trial(trial, [candidate], lexical)
        result['group'] = trial['group']
        diagnostics.append(result)
        best = result['endpoints'][0]
        print('Disclosed ranks', trial['trial'], best['exact'], best['hidden_correct'], best['accepted_steps'], best['stop'], flush=True)
    return {'lexical_model': 'data/english-words.json', 'max_steps': 20,
            'sources': ['data/placement-recovery-heldout.json', 'data/fourgram-recovery-readings.json'],
            'selection': 'strictly improving best single swap; retain current state on ties',
            'placement_finalists': placement_result, 'disclosed_rank_diagnostics': diagnostics}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-readings', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_readings:
        args.save_readings.write_text(json.dumps(result, indent=2) + '\n')
