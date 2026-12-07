"""Run the full native proposal budget on every placement of two planted ciphers."""

import argparse
import hashlib
import json
from pathlib import Path
from random import Random
from string import ascii_uppercase
from time import perf_counter

from component_connectivity import alphabets_for, legal_placements, placement, ranked_components
from english_model import heldout_windows
from fourgram_model import score
from independent_wheels import components_for
from native_wheel_search import run_jobs
from periods import DEFAULT_INPUT, read_cribs
from two_carry_controls import encode
from two_carry_wheels import model


def benchmark(proposals=3000, retain_all=False):
    _, public = read_cribs(DEFAULT_INPUT)
    known = {i-1 for i, _ in public}
    records = []
    for trial, (name, truth) in enumerate(list(heldout_windows().items())[:2]):
        rng = Random(160130 + trial)
        true_alphabets = tuple(''.join(rng.sample(ascii_uppercase, 26)) for _ in range(2))
        setting = (3 + trial, 7 + trial, 5, 7, 9)
        ciphertext = encode(truth, true_alphabets, setting)
        cribs = [(i, truth[i-1]) for i, _ in public]
        components, _ = model(components_for(ciphertext, cribs), *setting[:2])
        ranked = ranked_components(components, setting[2:])
        target = placement(ranked, true_alphabets)
        states = sorted(legal_placements(ranked))
        jobs = [{'ciphertext': ciphertext, 'cribs': cribs, 'setting': setting,
                 'alphabets': alphabets_for(ranked, state), 'seed': 23013 + index}
                for index, state in enumerate(states)]
        started = perf_counter()
        results = run_jobs(jobs, restarts=3, proposals=proposals)
        elapsed = perf_counter() - started
        for state, row in zip(states, results):
            row['placement'] = state
        ordered = sorted(results, key=lambda row: row['score'], reverse=True)
        true_rank = next(i for i, row in enumerate(ordered, 1) if row['placement'] == target)
        best = ordered[0]
        hidden = sum(a == b for i, (a, b) in enumerate(zip(truth, best['reading'])) if i not in known)
        record = {'trial': trial, 'sample': name, 'truth': truth, 'ciphertext': ciphertext,
                  'cribs': cribs, 'true_alphabets': true_alphabets, 'setting': setting,
                  'placements': len(states), 'true_placement': target,
                  'true_placement_rank': true_rank, 'truth_score': score(truth, known),
                  'exact': best['reading'] == truth, 'hidden_correct': hidden,
                  'seconds_including_verification': elapsed, 'top': ordered[:16],
                  'score_digest': hashlib.sha256(json.dumps([(r['placement'], r['score']) for r in results],
                                               separators=(',', ':')).encode('ascii')).hexdigest()}
        if retain_all:
            record['candidates'] = results
        records.append(record)
        print(trial, len(states), true_rank, record['exact'], hidden, best['score'], record['truth_score'], elapsed, flush=True)
    return {'seed_base': 23013, 'restarts': 3, 'proposals': proposals, 'score_order': 4,
            'warm_start': False, 'trials': records}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-readings', type=Path)
    args = parser.parse_args()
    result = benchmark()
    if args.save_readings:
        args.save_readings.write_text(json.dumps(result, indent=2) + '\n')
