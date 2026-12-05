"""Evaluate fourgram recovery on development passages and separate authors."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from string import ascii_uppercase

from english_model import heldout_windows
from fourgram_model import score
from independent_wheels import components_for
from periods import DEFAULT_INPUT, read_cribs
from two_carry_controls import encode
from two_carry_search import optimize
from two_carry_wheels import complete_alphabets, model


def benchmark():
    _, public = read_cribs(DEFAULT_INPUT)
    known = {i-1 for i, _ in public}
    trials = []
    totals = defaultdict(Counter)
    for trial, (name, truth) in enumerate(heldout_windows().items()):
        rng = Random(160130 + trial)
        true_alphabets = tuple(''.join(rng.sample(ascii_uppercase, 26)) for _ in range(2))
        setting = 3 + trial, 7 + trial, 5, 7, 9
        ciphertext = encode(truth, true_alphabets, setting)
        cribs = [(i, truth[i-1]) for i, _ in public]
        components, _ = model(components_for(ciphertext, cribs), *setting[:2])
        first = complete_alphabets(components, setting[2:])
        group = 'development' if trial < 4 else 'heldout authors'
        truth_score = score(truth, known)
        artifact = {'trial': trial, 'sample': name, 'group': group, 'truth': truth,
                    'ciphertext': ciphertext, 'setting': setting, 'cribs': cribs,
                    'seed': 160130 + trial, 'true_alphabets': true_alphabets,
                    'truth_score': truth_score, 'arms': []}
        for arm, alphabets in [('true crib ranks', true_alphabets), ('first packing', first)]:
            result = optimize(ciphertext, cribs, setting, alphabets, seed=160130 + trial,
                              restarts=3, proposals=3000, order=4)
            assert encode(result['reading'], result['alphabets'], setting) == ciphertext
            assert score(result['reading'], known) == result['score']
            assert all(result['reading'][i-1] == p for i, p in cribs)
            exact = result['reading'] == truth
            hidden = sum(a == b for i, (a, b) in enumerate(zip(truth, result['reading'])) if i not in known)
            better_wrong = not exact and result['score'] > truth_score
            counts = totals[group, arm]
            counts.update(trials=1, exact=int(exact), hidden_correct=hidden,
                          wrong_above_truth=int(better_wrong))
            artifact['arms'].append({'name': arm, 'initial_alphabets': alphabets,
                                     'exact': exact, 'hidden_correct': hidden,
                                     'wrong_above_truth': better_wrong, **result})
            print(trial, group, arm, exact, hidden, result['score'] - truth_score, flush=True)
        trials.append(artifact)
    return {'order': 4, 'restarts': 3, 'proposals_per_restart': 3000,
            'score_model': 'data/english-fourgrams.txt', 'trials': trials,
            'summary': [{'group': group, 'arm': arm, **counts}
                        for (group, arm), counts in totals.items()]}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-readings', type=Path)
    args = parser.parse_args()
    result = benchmark()
    print(json.dumps(result['summary'], indent=2))
    if args.save_readings:
        args.save_readings.write_text(json.dumps(result, indent=2) + '\n')
