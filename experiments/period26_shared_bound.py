"""Compare shared-variable bounds on a fixed diversified period-26 sample."""

import argparse
from bisect import bisect_right
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory, gettempdir
from time import perf_counter

from english_model import DATA
from fourgram_model import fourgram_table
from period24_keyword_completion import prepare, run_jobs
from period26_bound import CENSUS, source_data, verify_record
from periodic_keyword_alphabets import recover

SOURCE = Path(__file__).with_suffix('.cpp')


def executable():
    target = Path(gettempdir()) / ('k4-period26-shared-bound-' + sha256(SOURCE.read_bytes()).hexdigest()[:20])
    if not target.exists():
        with TemporaryDirectory(prefix='k4-period26-shared-bound-') as directory:
            temporary = Path(directory) / 'engine'
            subprocess.run(['g++', '-O3', '-std=c++17', str(SOURCE), '-o', str(temporary)], check=True)
            temporary.replace(target)
    return target


def sample_ordinals(memberships):
    ends = [0]
    for left, right in memberships:
        ends.append(ends[-1]+len(left)*len(right))
    total = ends[-1]
    selected = {i*(total-1)//1023 for i in range(1024)}
    selected.update(ends[:-1])
    selected.update(end-1 for end in ends[1:])
    return sorted(selected), ends


def locate(ordinal, memberships, ends):
    if not 0 <= ordinal < ends[-1]:
        raise ValueError('Pair ordinal outside census')
    group = bisect_right(ends, ordinal)-1
    left, right = memberships[group]
    a, b = divmod(ordinal-ends[group], len(right))
    return group, left[a], right[b]


def prunable(upper_bound, ordinal, incumbent_score, incumbent_ordinal):
    return upper_bound < incumbent_score or (upper_bound == incumbent_score and ordinal >= incumbent_ordinal)


def bounds(jobs, weights=None):
    known = {position-1 for position, _ in jobs[0]['cribs']}
    length = len(jobs[0]['ciphertext'])
    starts = [i for i in range(length-3) if any(j not in known for j in range(i, i+4))]
    weights = fourgram_table() if weights is None else weights
    lines = [' '.join(map(str, weights)), str(len(starts)), ' '.join(map(str, starts)), str(len(jobs))]
    for job in jobs:
        if len(job['ciphertext']) != length or {i-1 for i, _ in job['cribs']} != known:
            raise ValueError('A batch must share length and clue layout')
        free, base, changes = prepare(job)
        if free != [8, 9, 10] or len(job['key_mask']) != 26:
            raise ValueError('Expected the fixed three-variable period-26 scope')
        lines += [str(length), ' '.join(map(str, base)), str(len(changes))]
        lines += [' '.join(map(str, [position, variable, *letters])) for position, variable, letters in changes]
    binary = executable()
    began = perf_counter()
    process = subprocess.run([str(binary)], input='\n'.join(lines)+'\n', text=True,
                             capture_output=True, check=True)
    result = json.loads(process.stdout)
    result['process_seconds'] = perf_counter()-began
    return result


def run():
    began = perf_counter()
    ciphertext, cribs, alphabets, memberships, entries = source_data()
    ordinals, ends = sample_ordinals(memberships)
    if ends[-1] != 265330418:
        raise AssertionError('Unexpected census size')
    jobs, parents = [], []
    for ordinal in ordinals:
        group, left, right = locate(ordinal, memberships, ends)
        plain, cipher = alphabets[left], alphabets[right]
        jobs.append(dict(ciphertext=ciphertext, cribs=cribs, plain_alphabet=plain,
                         cipher_alphabet=cipher,
                         key_mask=recover(ciphertext, cribs, plain, cipher, 26)['key_mask']))
        parents.append(dict(ordinal=ordinal, group=group, plaintext_id=left, ciphertext_id=right))
    # Both algorithms evaluate the same frozen set. No score-based sampling.
    optimized, exact_seconds = run_jobs(jobs)
    bounded = bounds(jobs)
    if len(bounded['rows']) != len(jobs):
        raise AssertionError('Wrong number of native bound rows')
    records = []
    for parent, optimum, upper in zip(parents, optimized, bounded['rows']):
        if not optimum['score'] <= upper['shared_bound'] <= upper['old_bound']:
            raise AssertionError('Bound inequality failed')
        records.append(dict(parent, **optimum, **upper))
    best = min(records, key=lambda row: (-row['score'], row['ordinal'], row['assignment_index']))
    sample_seed_pruning = {name: sum(prunable(record[name+'_bound'], record['ordinal'], best['score'], best['ordinal'])
                                     for record in records) for name in ('old', 'shared')}
    prior_path = DATA/'period26-bound-pilot.json'
    prior = json.loads(prior_path.read_text())
    verified_prior = verify_record(prior, ciphertext, cribs, alphabets)
    prior_ordinal = prior['best_pair']
    _, prior_left, prior_right = locate(prior_ordinal, memberships, ends)
    if (prior_left, prior_right) != (prior['plaintext_id'], prior['ciphertext_id']):
        raise AssertionError('Prior incumbent ordinal mismatch')
    incumbent = min([dict(best, source='fixed diversified sample'),
                     dict(verified_prior, ordinal=prior_ordinal, source='verified Stage 57 prefix')],
                    key=lambda row: (-row['score'], row['ordinal'], row['assignment_index']))
    for record in records:
        for name in ('old', 'shared'):
            record[name+'_prunable'] = prunable(record[name+'_bound'], record['ordinal'], incumbent['score'], incumbent['ordinal'])
    old_seconds = sum(row['old_seconds'] for row in records)
    shared_seconds = sum(row['shared_seconds'] for row in records)
    # This model excludes Python preparation, key recovery and startup. It
    # deliberately does not treat the systematic sample as a probability sample.
    count = len(records)
    exact_per_pair = exact_seconds/count
    old_survivors = sum(not row['old_prunable'] for row in records)
    shared_survivors = sum(not row['shared_prunable'] for row in records)
    scenario = {}
    for name, bound_seconds, survivors in (('old', old_seconds, old_survivors),
                                           ('shared', shared_seconds, shared_survivors)):
        scenario[name+'_single_core_seconds'] = ends[-1]*(bound_seconds/count + survivors/count*exact_per_pair)
    best_job = jobs[ordinals.index(best['ordinal'])]
    result = dict(sample_count=count, total_pairs=ends[-1], selection='1024 floor-spaced global ordinals plus each group first and last, deduplicated',
                  ordinal_sha256=sha256(('\n'.join(map(str, ordinals))+'\n').encode('ascii')).hexdigest(),
                  census_sha256=sha256(CENSUS.read_bytes()).hexdigest(),
                  native_source_sha256=sha256(SOURCE.read_bytes()).hexdigest(),
                  exact_engine_source_sha256=sha256(Path(__file__).with_name('period24_complete.cpp').read_bytes()).hexdigest(),
                  model_counts_sha256=sha256((DATA/'english-fourgrams.txt').read_bytes()).hexdigest(),
                  sample_seed=dict(best, plain_alphabet=best_job['plain_alphabet'], cipher_alphabet=best_job['cipher_alphabet'],
                            plain_keyword_recipe=entries[best_job['plain_alphabet']], cipher_keyword_recipe=entries[best_job['cipher_alphabet']]),
                  incumbent={key: incumbent[key] for key in ('ordinal', 'score', 'assignment_index', 'plaintext_id',
                                                              'ciphertext_id', 'source', 'reading', 'key')},
                  prior_artifact_sha256=sha256(prior_path.read_bytes()).hexdigest(),
                  sample_seed_pruning=sample_seed_pruning,
                  old_pruned=count-old_survivors, shared_pruned=count-shared_survivors,
                  old_bound_seconds=old_seconds, shared_bound_seconds=shared_seconds,
                  exact_batch_seconds=exact_seconds, bound_process_seconds=bounded['process_seconds'],
                  bound_precompute_seconds=bounded['precompute_seconds'],
                  factor_lookups=sum(row['factor_lookups'] for row in records),
                  sampled_implicit_completions=count*26**3,
                  scenario=scenario, seconds=perf_counter()-began, records=records)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({key: value for key, value in result.items() if key != 'records'}, indent=2))
