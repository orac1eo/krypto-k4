"""Increase native placement budgets tenfold and rerank all returned readings lexically."""

import argparse
import json
from pathlib import Path

from lexical_model import trained_model
from native_placement_recovery import benchmark


def run():
    result = benchmark(proposals=30000, retain_all=True)
    lexical = trained_model()
    for trial in result['trials']:
        candidates = trial['candidates']
        for candidate in candidates:
            candidate['lexical_score'] = lexical.score(candidate['reading'])
        ordered = sorted(candidates, key=lambda row: row['lexical_score'], reverse=True)
        target = next(row for row in candidates if row['placement'] == trial['true_placement'])
        best = ordered[0]
        known = {i-1 for i, _ in trial['cribs']}
        trial['truth_present'] = any(row['reading'] == trial['truth'] for row in candidates)
        trial['true_placement_result'] = target
        trial['truth_lexical_score'] = lexical.score(trial['truth'])
        trial['lexical_top'] = ordered[:10]
        trial['lexical_exact'] = best['reading'] == trial['truth']
        trial['lexical_hidden_correct'] = sum(a == b for i, (a, b) in enumerate(zip(trial['truth'], best['reading']))
                                              if i not in known)
        print('Lexical', trial['trial'], 'truth present', trial['truth_present'],
              'exact', trial['lexical_exact'], 'hidden', trial['lexical_hidden_correct'],
              'best', best['lexical_score'], 'truth', trial['truth_lexical_score'], flush=True)
    result['lexical_model'] = 'data/english-words.json'
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-readings', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_readings:
        args.save_readings.write_text(json.dumps(result, indent=2) + '\n')
