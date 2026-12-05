"""Compare disclosed and first-feasible crib ranks on four planted wheel ciphers."""

import argparse
import json
from pathlib import Path
from random import Random
from string import ascii_uppercase

from english_model import heldout_windows, trigram_table
from independent_wheels import components_for
from periods import DEFAULT_INPUT, read_cribs
from two_carry_search import optimize
from two_carry_wheels import complete_alphabets, model


def encode(text, alphabets, setting):
    plain, cipher = alphabets
    q, r, a, b, d = setting
    state = 0
    output = []
    for i, p in enumerate(text):
        if i:
            state += a + (b if i % q == 0 else 0) + (d if i % r == 0 else 0)
        output.append(cipher[(plain.index(p) + state) % 26])
    return ''.join(output)


def benchmark(save_readings=None):
    _, public = read_cribs(DEFAULT_INPUT)
    rows = []
    artifacts = []
    for trial, truth in enumerate(list(heldout_windows().values())[:4]):
        rng = Random(160130 + trial)
        true_alphabets = tuple(''.join(rng.sample(ascii_uppercase, 26)) for _ in range(2))
        setting = 3 + trial, 7 + trial, 5, 7, 9
        ciphertext = encode(truth, true_alphabets, setting)
        cribs = [(i, truth[i-1]) for i, _ in public]
        known = {i - 1 for i, _ in cribs}
        starts = [i for i in range(len(truth) - 2) if any(j not in known for j in range(i, i + 3))]
        weights = trigram_table()

        def audit_score(text):
            ranks = [ord(c) - 65 for c in text]
            return sum(weights[676 * ranks[i] + 26 * ranks[i+1] + ranks[i+2]] for i in starts)

        truth_score = audit_score(truth)
        components, _ = model(components_for(ciphertext, cribs), *setting[:2])
        first = complete_alphabets(components, setting[2:])
        artifact = {'trial': trial, 'truth': truth, 'ciphertext': ciphertext,
                    'setting': setting, 'true_alphabets': true_alphabets,
                    'seed': 160130 + trial, 'cribs': cribs, 'truth_score': truth_score,
                    'scored_windows': starts, 'arms': []}
        for arm, alphabets in [('true crib ranks', true_alphabets), ('first packing', first)]:
            result = optimize(ciphertext, cribs, setting, alphabets, seed=160130 + trial)
            assert encode(result['reading'], result['alphabets'], setting) == ciphertext
            assert audit_score(result['reading']) == result['score']
            artifact['arms'].append({'name': arm, 'initial_alphabets': alphabets, **result})
            hidden = sum(a == b for i, (a, b) in enumerate(zip(truth, result['reading']), 1)
                         if i not in dict(cribs))
            rows.append((trial, arm, result['reading'] == truth, hidden, result['score'],
                         truth_score, result['score'] - truth_score, len(starts)))
        artifacts.append(artifact)
    if save_readings is not None:
        payload = {'experiment': 'Stage 16 conditional two-carry recovery',
                   'restarts': 3, 'proposals_per_restart': 3000,
                   'score_model': 'data/english-trigrams.txt', 'trials': artifacts}
        Path(save_readings).write_text(json.dumps(payload, indent=2) + '\n')
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-readings', type=Path)
    args = parser.parse_args()
    print('Trial, supplied ranks, exact reading, hidden letters correct, recovered score, truth score, difference, scored windows')
    for row in benchmark(args.save_readings):
        print(*row)
