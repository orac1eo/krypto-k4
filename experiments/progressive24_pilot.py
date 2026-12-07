"""Bounded serial/parallel pilot for progressive length-24 completion."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from english_model import DATA
from period24_keyword_completion import run_jobs
from period26_bound import source_data
from periodic_keyword_alphabets import recover as periodic_recover
from progressive_catalogue import recover as progressive_recover
from progressive_long_catalogue import LongBatch, summarize
from progressive23_completion import verify_original

CENSUS = DATA/'progressive-long-catalogue.json'


def corrected_job(ciphertext, cribs, plain, cipher, drift):
    corrected = ''.join(cipher[(cipher.index(letter)-drift*(i//24))%26]
                        for i, letter in enumerate(ciphertext))
    key = periodic_recover(corrected, cribs, plain, cipher, 24)['key_mask']
    if key != progressive_recover(ciphertext, cribs, plain, cipher, 24, drift)['key_mask']:
        raise AssertionError('Drift correction changes the forced primer')
    if [i for i, value in enumerate(key) if value is None] != list(range(10, 15)):
        raise AssertionError('Unexpected free phases')
    return dict(ciphertext=corrected, cribs=cribs, plain_alphabet=plain,
                cipher_alphabet=cipher, key_mask=key)


def sample_ranges(total):
    if total < 192:
        raise ValueError('Insufficient parents for six disjoint sample ranges')
    ranges = [(i*(total-32)//5, i*(total-32)//5+32) for i in range(6)]
    if any(left[1] > right[0] for left, right in zip(ranges, ranges[1:])):
        raise AssertionError('Pilot ranges overlap')
    return ranges


def run():
    began = perf_counter()
    census = json.loads(CENSUS.read_text())
    if not census['complete']:
        raise ValueError('Stage72 census must be complete')
    ciphertext, cribs, alphabets, _, _ = source_data()
    batch = LongBatch(ciphertext, cribs, alphabets)
    try:
        raw = batch.request(24, perf_counter()+120)
    finally:
        batch.close()
    periodic = json.loads((DATA/'periodic-keyword-alphabets.json').read_text())
    checked = summarize(raw, ciphertext, cribs, alphabets, periodic)
    expected = next(row for row in census['periods'] if row['period']==24)
    if checked['drifts'] != expected['drifts'] or checked['free_slots'] != list(range(10, 15)):
        raise AssertionError('Regenerated parent memberships differ from Stage72')
    parents = [(row['drift'], a, b) for row in raw['drifts'] for left, right in row['matches']
               for a in raw['plain_groups'][left] for b in raw['cipher_groups'][right]]
    if len(parents) != 15224 or len(set(parents)) != 15224:
        raise AssertionError('Expected all15224 labelled parents')
    order_bytes = ''.join(f'{i},{d},{a},{b}\n' for i, (d, a, b) in enumerate(parents)).encode('ascii')
    ranges = sample_ranges(len(parents))
    batches, labels = [], []
    for start, end in ranges:
        jobs, records = [], []
        for ordinal in range(start, end):
            drift, a, b = parents[ordinal]
            jobs.append(corrected_job(ciphertext, cribs, alphabets[a], alphabets[b], drift))
            records.append(dict(ordinal=ordinal, drift=drift, plaintext_id=a, ciphertext_id=b,
                                plain_alphabet=alphabets[a], cipher_alphabet=alphabets[b]))
        batches.append(jobs)
        labels.append(records)
    timings, outputs = {}, {}
    for mode, workers in (('serial', 1), ('parallel', 6)):
        started = perf_counter()
        def worker(index):
            result, native_seconds = run_jobs(batches[index])
            for row, parent in zip(result, labels[index]):
                verify_original(row, ciphertext, cribs, parent['plain_alphabet'], parent['cipher_alphabet'], parent['drift'])
            return result, native_seconds
        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(worker, range(6)))
        timings[mode] = dict(wall_seconds=perf_counter()-started,
                             native_batch_seconds=[seconds for _, seconds in results],
                             native_seconds_sum=sum(seconds for _, seconds in results))
        outputs[mode] = [row for result, _ in results for row in result]
    if outputs['serial'] != outputs['parallel']:
        raise AssertionError('Serial and parallel optima, ties or work counters disagree')
    records = [dict(parent, **row) for group, result in zip(labels, [outputs['serial'][i*32:(i+1)*32] for i in range(6)])
               for parent, row in zip(group, result)]
    old = json.loads((DATA/'period24-keyword-completion.json').read_text())
    ordinary = {(row['plaintext_id'], row['ciphertext_id']): row for row in old['best_per_pair']}
    ordinary_checked = 0
    for row in records:
        if row['drift'] == 0:
            prior = ordinary[row['plaintext_id'], row['ciphertext_id']]
            for key in ('score', 'assignment_index', 'key', 'reading'):
                if row[key] != prior[key]:
                    raise AssertionError('Drift-zero optimum differs from Stage55')
            ordinary_checked += 1
    parallel_seconds = timings['parallel']['wall_seconds']
    serial_seconds = timings['serial']['wall_seconds']
    same_rate = len(parents)/192*parallel_seconds
    return dict(scope='six fixed disjoint32-parent ranges; full15224-parent completion not launched',
                parent_count=len(parents), sampled_parents=192, ranges=ranges,
                parent_order='drift, plaintext-signature group, plaintext member, ciphertext member',
                parent_order_sha256=sha256(order_bytes).hexdigest(), records=records, timings=timings,
                ordinary_parents_cross_checked=ordinary_checked,
                dp_transitions=sum(row['transitions'] for row in records),
                factor_evaluations=sum(row['factor_evaluations'] for row in records),
                sampled_implicit_completions=192*26**5, full_implicit_completions=len(parents)*26**5,
                measured_speedup=serial_seconds/parallel_seconds,
                same_rate_full_parallel_seconds=same_rate,
                planning_seconds_with_twofold_allowance=2*same_rate,
                best_sample=max(records, key=lambda row: row['score']),
                census_sha256=sha256(CENSUS.read_bytes()).hexdigest(),
                model_counts_sha256=sha256((DATA/'english-fourgrams.txt').read_bytes()).hexdigest(),
                native_engine_sha256=sha256(Path(__file__).with_name('period24_complete.cpp').read_bytes()).hexdigest(),
                wrapper_source_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                ordinary_results_sha256=sha256((DATA/'period24-keyword-completion.json').read_bytes()).hexdigest(),
                seconds=perf_counter()-began)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({key: value for key, value in result.items() if key != 'records'}, indent=2))
