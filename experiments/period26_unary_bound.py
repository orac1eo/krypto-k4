"""Frozen unary-relaxation proof checks and paired native cascade benchmark."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import subprocess
from tempfile import TemporaryDirectory, gettempdir
from time import perf_counter

from english_model import DATA
from period26_ranges import COUNTERS, WINNER, context, verify_winner, winner_order

SOURCE = Path(__file__).with_suffix('.cpp')
SAMPLE = DATA/'period26-shared-bound.json'
SECOND_SEED = dict(ordinal=89100361, plaintext_id=9438, ciphertext_id=59373,
                   assignment_index=1390, score=-224005)


def executable():
    target = Path(gettempdir()) / ('k4-period26-unary-' + sha256(SOURCE.read_bytes()).hexdigest()[:20])
    if not target.exists():
        with TemporaryDirectory(prefix='k4-period26-unary-') as directory:
            temporary = Path(directory)/'engine'
            subprocess.run(['g++', '-O3', '-std=c++17', str(SOURCE), '-o', str(temporary)], check=True)
            temporary.replace(target)
    return target


def run_cases(ctx, cases, seed, mode, directory, input_path=None):
    path = Path(directory)/'cases.txt'
    path.write_text(str(len(cases))+'\n'+' '.join(map(str, cases))+'\n')
    command = [str(executable()), str(input_path or ctx['input_path']), str(path)]
    command += [str(seed[key]) for key in ('score', 'ordinal', 'plaintext_id', 'ciphertext_id', 'assignment_index')]
    command.append(mode)
    began = perf_counter()
    process = subprocess.run(command, capture_output=True, text=True, check=True)
    row = json.loads(process.stdout)
    row['process_seconds'] = perf_counter()-began
    if row['visited'] != len(cases) or sum(row[key] for key in ('old_pruned', 'unary_pruned', 'shared_pruned', 'completed')) != len(cases):
        raise AssertionError('Cascade accounting mismatch')
    if row['shared_lookups'] != (len(cases)-row['old_pruned']-row['unary_pruned'])*11076:
        raise AssertionError('Shared factor count mismatch')
    if row['exact_lookups'] != row['completed']*146276:
        raise AssertionError('Exact factor count mismatch')
    expected_unary = (len(cases)-row['old_pruned'])*2028 if mode != 'baseline' else 0
    if row['unary_lookups'] != expected_unary:
        raise AssertionError('Unary factor count mismatch')
    return row


def run():
    began = perf_counter()
    sample = json.loads(SAMPLE.read_text())
    records = sample['records']
    cases = [row['ordinal'] for row in records]
    if len(cases) != 1072 or len(set(cases)) != 1072:
        raise ValueError('Expected the frozen 1072-label sample')
    with TemporaryDirectory(prefix='k4-unary-benchmark-') as directory:
        ctx = context(directory)
        seeds = [ctx['manifest']['seed'], SECOND_SEED]
        verified_seeds = [verify_winner(seed, ctx) for seed in seeds]
        inspected = run_cases(ctx, cases, seeds[0], 'inspect', directory)
        if len(inspected['inspections']) != len(records):
            raise AssertionError('Wrong inspection count')
        for saved, row in zip(records, inspected['inspections']):
            if (row['ordinal'], row['score'], row['assignment_index'], row['old_bound'], row['shared_bound']) != (
                    saved['ordinal'], saved['score'], saved['assignment_index'], saved['old_bound'], saved['shared_bound']):
                raise AssertionError('Inspection differs from independently saved Stage 58 optimum')
            if not row['score'] <= row['unary_bound'] <= row['old_bound']:
                raise AssertionError('Unary relaxation inequality failed')
        scenarios = []
        for seed in seeds:
            trials = []
            # Three paired repetitions, with alternating order declared in advance.
            for repetition in range(3):
                order = ('baseline', 'unary') if repetition % 2 == 0 else ('unary', 'baseline')
                pair = {}
                for mode in order:
                    row = run_cases(ctx, cases, seed, mode, directory)
                    verify_winner(row, ctx)
                    if winner_order(row) != winner_order(seed):
                        raise AssertionError('Unexpected change to the fixed sampled incumbent')
                    pair[mode] = row
                trials.append(pair)
            summary = {}
            for mode in ('baseline', 'unary'):
                values = [pair[mode] for pair in trials]
                for key in (*COUNTERS, 'unary_pruned', 'unary_lookups', *WINNER):
                    if any(row[key] != values[0][key] for row in values):
                        raise AssertionError('Repeated cascade counters differ')
                summary[mode] = {key: values[0][key] for key in (*COUNTERS, 'unary_pruned', 'unary_lookups', *WINNER)}
                summary[mode].update(median_scan_seconds=median(row['scan_seconds'] for row in values),
                                     median_process_seconds=median(row['process_seconds'] for row in values))
            scenarios.append(dict(seed=seed, trials=trials, summary=summary,
                                  measured_scan_speedup=summary['baseline']['median_scan_seconds']/summary['unary']['median_scan_seconds'],
                                  measured_process_speedup=summary['baseline']['median_process_seconds']/summary['unary']['median_process_seconds']))
        return dict(scope='1072 frozen Stage 58 labels, three cyclic unary preferences, two fixed verified seeds',
                    sample_sha256=sha256(SAMPLE.read_bytes()).hexdigest(),
                    native_source_sha256=sha256(SOURCE.read_bytes()).hexdigest(),
                    controller_source_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                    input_manifest=ctx['manifest'], seeds=verified_seeds, inspected=inspected,
                    scenarios=scenarios, seconds=perf_counter()-began,
                    production_changed=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({key: value for key, value in result.items() if key not in ('inspected', 'scenarios', 'input_manifest', 'seeds')}, indent=2))
    for scenario in result['scenarios']:
        print(scenario['seed']['score'], json.dumps(scenario['summary']), scenario['measured_scan_speedup'])
