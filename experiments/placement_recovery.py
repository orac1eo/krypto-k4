"""Measure whether exhaustive observed-placement screening retains planted truth."""

import argparse
import hashlib
import json
from pathlib import Path
from random import Random
from string import ascii_uppercase

from component_connectivity import placement, ranked_components
from english_model import heldout_windows
from fourgram_model import score
from independent_wheels import components_for
from periods import DEFAULT_INPUT, read_cribs
from placement_search import refine, screen
from two_carry_controls import encode
from two_carry_wheels import model


def benchmark(trials):
    _, public = read_cribs(DEFAULT_INPUT)
    known = {i-1 for i, _ in public}
    passages = list(heldout_windows().items())
    results = []
    for trial in trials:
        name, truth = passages[trial]
        rng = Random(160130 + trial)
        alphabets = tuple(''.join(rng.sample(ascii_uppercase, 26)) for _ in range(2))
        setting = 3 + trial, 7 + trial, 5, 7, 9
        ciphertext = encode(truth, alphabets, setting)
        cribs = [(i, truth[i-1]) for i, _ in public]
        components, _ = model(components_for(ciphertext, cribs), *setting[:2])
        target = placement(ranked_components(components, setting[2:]), alphabets)
        screened, counts = screen(ciphertext, cribs, [setting])
        ordered = sorted(screened, key=lambda row: row['score'], reverse=True)
        truth_rank = next(i for i, row in enumerate(ordered, 1) if tuple(row['placement']) == target)
        refined = refine(ciphertext, cribs, screened)
        best = refined[0]
        assert encode(best['reading'], best['alphabets'], setting) == ciphertext
        hidden = sum(a == b for i, (a, b) in enumerate(zip(truth, best['reading'])) if i not in known)
        result = {'trial': trial, 'sample': name, 'truth': truth, 'ciphertext': ciphertext,
                  'true_alphabets': alphabets, 'setting': setting, 'cribs': cribs,
                  'placements': len(screened), 'true_placement': target,
                  'true_placement_screen_rank': truth_rank, 'true_placement_retained': truth_rank <= 16,
                  'truth_score': score(truth, known), 'exact': best['reading'] == truth,
                  'hidden_correct': hidden, 'best': best, 'refined': refined,
                  'screen_score_digest': hashlib.sha256(json.dumps(
                      [(row['placement'], row['score']) for row in screened],
                      separators=(',', ':')).encode('ascii')).hexdigest()}
        results.append(result)
        print({k: result[k] for k in ('trial', 'placements', 'true_placement_screen_rank',
                                     'true_placement_retained', 'exact', 'hidden_correct')},
              'best score', best['score'], 'truth score', result['truth_score'], flush=True)
    return {'score_order': 4, 'screen_seed': 22013, 'screen_restarts': 1,
            'screen_proposals': 400, 'keep': 16, 'warm_first_refine_restart': True,
            'refine_seed': 22013000, 'refine_restarts': 3, 'refine_proposals': 10000,
            'trials': results}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--trials', type=int, nargs='+', default=[0, 1])
    parser.add_argument('--save-readings', type=Path)
    args = parser.parse_args()
    result = benchmark(args.trials)
    if args.save_readings:
        args.save_readings.write_text(json.dumps(result, indent=2) + '\n')
