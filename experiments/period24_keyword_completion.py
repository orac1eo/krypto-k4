"""Exact max-sum completion of every period-24 keyword-alphabet pair."""

import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
import subprocess
from tempfile import TemporaryDirectory, gettempdir
from time import perf_counter

from english_model import DATA
from fourgram_model import fourgram_table, score
from keyword_wheels import catalogue
from periodic_keyword_alphabets import join_groups, recover
from periods import DEFAULT_INPUT, read_cribs


SOURCE = Path(__file__).with_name('period24_complete.cpp')
CENSUS = DATA / 'periodic-keyword-alphabets.json'


def executable():
    target = Path(gettempdir()) / ('k4-period24-complete-' + sha256(SOURCE.read_bytes()).hexdigest()[:20])
    if not target.exists():
        with TemporaryDirectory(prefix='k4-period24-complete-') as directory:
            temporary = Path(directory) / 'engine'
            subprocess.run(['g++', '-O3', '-std=c++17', str(SOURCE), '-o', str(temporary)], check=True)
            temporary.replace(target)
    return target


def prepare(job):
    key = job['key_mask']
    free = [i for i, value in enumerate(key) if value is None]
    if not free or len(free) > 8 or free != list(range(free[0], free[-1]+1)):
        raise ValueError('Expected one to eight consecutive free key slots')
    if sorted(job['plain_alphabet']) != sorted(job['cipher_alphabet']) or sorted(job['plain_alphabet']) != list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'):
        raise ValueError('Expected two complete letter permutations')
    if any(value is not None and value not in range(26) for value in key):
        raise ValueError('Key values must be ranks modulo 26')
    base, changes = [], []
    for i, letter in enumerate(job['ciphertext']):
        rank = job['cipher_alphabet'].index(letter)
        phase = i % len(key)
        letters = [ord(job['plain_alphabet'][(rank-value) % 26])-65 for value in range(26)]
        base.append(letters[0 if key[phase] is None else key[phase]])
        if key[phase] is None:
            changes.append((i, free.index(phase), letters))
    return free, base, changes


def checked_result(job, values):
    value, assignment, transitions, factor_entries, factor_evaluations, stage_entries = values
    free, _, _ = prepare(job)
    offsets = [0]*len(free)
    remaining = assignment
    for j in range(len(free)-1, -1, -1):
        offsets[j] = remaining % 26
        remaining //= 26
    if remaining:
        raise AssertionError('Assignment index exceeds the complete key space')
    key = job['key_mask'].copy()
    for phase, offset in zip(free, offsets):
        key[phase] = offset
    plain, cipher = job['plain_alphabet'], job['cipher_alphabet']
    reading = ''.join(plain[(cipher.index(letter)-key[i % len(key)]) % 26]
                      for i, letter in enumerate(job['ciphertext']))
    rebuilt = ''.join(cipher[(plain.index(letter)+key[i % len(key)]) % 26]
                      for i, letter in enumerate(reading))
    known = {position-1 for position, _ in job['cribs']}
    if rebuilt != job['ciphertext'] or any(reading[i-1] != ch for i, ch in job['cribs']):
        raise AssertionError('Completed key fails ciphertext or clue verification')
    if score(reading, known) != value:
        raise AssertionError('Native optimum disagrees with the Python scorer')
    expected_transitions = sum(26**(min(i, 3)+1) for i in range(len(free)))
    if transitions != expected_transitions:
        raise AssertionError('Unexpected dynamic-programming transition count')
    return {'score': value, 'assignment_index': assignment, 'key': key, 'reading': reading,
            'transitions': transitions, 'factor_entries': factor_entries,
            'factor_evaluations': factor_evaluations, 'stage_entries': stage_entries,
            'dp_state_entries': 1+sum(26**min(i, 3) for i in range(1, len(free)+1)),
            'maximum_states_per_layer': 26**min(len(free), 3)}


def run_jobs(jobs):
    if not jobs:
        raise ValueError('Expected at least one completion job')
    known = {i-1 for i, _ in jobs[0]['cribs']}
    length = len(jobs[0]['ciphertext'])
    starts = [i for i in range(length-3) if any(j not in known for j in range(i, i+4))]
    weights = fourgram_table()
    lines = ['TEXT', str(len(weights)), ' '.join(map(str, weights)),
             str(len(starts)), ' '.join(map(str, starts)), str(len(jobs))]
    for job in jobs:
        if len(job['ciphertext']) != length or {i-1 for i, _ in job['cribs']} != known:
            raise ValueError('A batch must share text length and clue positions')
        free, base, changes = prepare(job)
        lines += [f'{length} {len(free)}', ' '.join(map(str, base)), str(len(changes))]
        lines += [' '.join(map(str, [position, variable, *letters])) for position, variable, letters in changes]
    binary = executable()
    started = perf_counter()
    process = subprocess.run([str(binary)], input='\n'.join(lines)+'\n', text=True,
                             capture_output=True, check=True)
    native_seconds = perf_counter()-started
    rows = process.stdout.splitlines()
    if len(rows) != len(jobs):
        raise AssertionError('Wrong number of native results')
    results = [checked_result(job, list(map(int, row.split()))) for job, row in zip(jobs, rows)]
    return results, native_seconds


def run_factors(cases):
    """Expose the same DP to independent small-domain factor tests."""
    lines = ['FACTORS', str(len(cases))]
    for domain, variables, factors in cases:
        lines.append(f'{domain} {variables} {len(factors)}')
        for start, width, values in factors:
            if len(values) != domain**width:
                raise ValueError('Wrong factor table size')
            lines += [f'{start} {width}', ' '.join(map(str, values))]
    process = subprocess.run([str(executable())], input='\n'.join(lines)+'\n', text=True,
                             capture_output=True, check=True)
    rows = [list(map(int, row.split())) for row in process.stdout.splitlines()]
    if len(rows) != len(cases):
        raise AssertionError('Wrong number of factor-test results')
    return rows


def saved_jobs(limit=None):
    census = json.loads(CENSUS.read_text())
    for path, key in ((DEFAULT_INPUT, 'reference_sha256'), (DATA/'english-words.json', 'vocabulary_sha256'),
                      (DATA/'english-fourgrams.txt', 'model_counts_sha256')):
        if sha256(path.read_bytes()).hexdigest() != census[key]:
            raise ValueError('Stage 54 input hash changed: ' + str(path))
    words = json.loads((DATA/'english-words.json').read_text())['counts']
    entries = catalogue(words)
    alphabets = list(entries)
    if sha256(('\n'.join(alphabets)+'\n').encode('ascii')).hexdigest() != census['catalogue_sha256']:
        raise ValueError('Alphabet catalogue order or membership changed')
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    row, memberships = join_groups(ciphertext, cribs, alphabets, 24)
    expected = next(item for item in census['periods'] if item['period'] == 24)
    if row['groups'] != expected['groups'] or row['free_slots'] != [10, 11, 12, 13, 14]:
        raise AssertionError('Regenerated period-24 memberships disagree with the census')
    pairs = [(a, b) for left, right in memberships for a, b in product(left, right)]
    if len(pairs) != 576 or len(set(pairs)) != 576:
        raise AssertionError('Expected every one of the 576 labelled alphabet pairs')
    jobs, parents = [], []
    for plain_id, cipher_id in pairs[:limit]:
        plain, cipher = alphabets[plain_id], alphabets[cipher_id]
        key = recover(ciphertext, cribs, plain, cipher, 24)['key_mask']
        jobs.append({'ciphertext': ciphertext, 'cribs': cribs, 'plain_alphabet': plain,
                     'cipher_alphabet': cipher, 'key_mask': key})
        parents.append({'plaintext_id': plain_id, 'ciphertext_id': cipher_id,
                        'plain_alphabet': plain, 'cipher_alphabet': cipher,
                        'plain_keyword_recipe': entries[plain], 'cipher_keyword_recipe': entries[cipher]})
    return jobs, parents


def controls():
    words = json.loads((DATA/'english-words.json').read_text())['counts']
    alphabets = list(catalogue(words))
    windows = json.loads((DATA/'english-windows.json').read_text())
    _, layout = read_cribs(DEFAULT_INPUT)
    positions = [i for i, _ in layout]
    jobs, truths, records = [], [], []
    for trial, (name, truth) in enumerate(windows.items()):
        rng = Random(55013+trial)
        plain, cipher = [rng.choice(alphabets) for _ in range(2)]
        key = [rng.randrange(26) for _ in range(24)]
        # Independent advancing-key encoder, without the recovery helper.
        phase, output = 0, []
        for letter in truth:
            shifted = (plain.index(letter)+key[phase]) % 26
            output.append(cipher[shifted])
            phase = (phase+1) % 24
        ciphertext = ''.join(output)
        cribs = [(i, truth[i-1]) for i in positions]
        observed = {(i-1) % 24 for i in positions}
        jobs.append({'ciphertext': ciphertext, 'cribs': cribs, 'plain_alphabet': plain,
                     'cipher_alphabet': cipher,
                     'key_mask': [value if i in observed else None for i, value in enumerate(key)]})
        truths.append(truth)
        records.append({'sample': name, 'seed': 55013+trial, 'truth': truth,
                        'plain_alphabet': plain, 'cipher_alphabet': cipher,
                        'ciphertext': ciphertext, 'planted_key': key})
    results, native_seconds = run_jobs(jobs)
    known = {i-1 for i in positions}
    for record, truth, result in zip(records, truths, results):
        record.update(result=result, exact=result['reading'] == truth,
                      truth_score=score(truth, known),
                      hidden_correct=sum(a == b for i, (a, b) in enumerate(zip(result['reading'], truth)) if i not in known))
    return {'trials': records, 'native_seconds': native_seconds,
            'windows_sha256': sha256((DATA/'english-windows.json').read_bytes()).hexdigest()}


def run(limit=None, include_controls=False):
    started = perf_counter()
    jobs, parents = saved_jobs(limit)
    results, native_seconds = run_jobs(jobs)
    records = [{'parent': i, **parent, **result} for i, (parent, result) in enumerate(zip(parents, results))]
    records.sort(key=lambda row: (-row['score'], row['plaintext_id'], row['ciphertext_id'], row['assignment_index']))
    result = {'pairs_optimized': len(jobs), 'implicit_completions': len(jobs)*26**5,
              'dp_transitions': sum(row['transitions'] for row in records),
              'factor_evaluations': sum(row['factor_evaluations'] for row in records),
              'factor_entries': sum(row['factor_entries'] for row in records),
              'stage_entries': sum(row['stage_entries'] for row in records),
              'dp_state_entries': sum(row['dp_state_entries'] for row in records),
              'maximum_states_per_layer': max(row['maximum_states_per_layer'] for row in records),
              'best_per_pair': records, 'native_seconds': native_seconds, 'seconds': perf_counter()-started,
              'census_sha256': sha256(CENSUS.read_bytes()).hexdigest(),
              'model_counts_sha256': sha256((DATA/'english-fourgrams.txt').read_bytes()).hexdigest(),
              'native_source_sha256': sha256(SOURCE.read_bytes()).hexdigest()}
    if include_controls:
        result['controls'] = controls()
    print(json.dumps({key: value for key, value in result.items() if key not in ('best_per_pair', 'controls')}, indent=2))
    print('Best:', records[0]['score'], records[0]['reading'])
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--limit', type=int)
    parser.add_argument('--controls', action='store_true')
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run(args.limit, args.controls)
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
