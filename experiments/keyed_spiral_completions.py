"""Exact native enumeration of the three unobserved period-26 key slots."""
import argparse
import hashlib
from itertools import permutations
import json
from pathlib import Path
from random import Random
import subprocess
from tempfile import TemporaryDirectory, gettempdir
from time import perf_counter

from fourgram_model import fourgram_table, score
from keyed_spiral_periodic import composed_route
from material_clue import CONVENTIONS
from periods import DEFAULT_INPUT, read_cribs

SOURCE = Path(__file__).with_name('spiral_complete.cpp')


def executable():
    target = Path(gettempdir()) / ('k4-spiral-complete-'+hashlib.sha256(SOURCE.read_bytes()).hexdigest()[:20])
    if not target.exists():
        with TemporaryDirectory(prefix='k4-spiral-complete-') as directory:
            temporary = Path(directory)/'engine'
            subprocess.run(['g++', '-O3', '-std=c++17', str(SOURCE), '-o', str(temporary)], check=True)
            temporary.replace(target)
    return target


def prepare(job):
    plain, cipher, sign = CONVENTIONS[job['convention']]
    route, text = job['route'], job['ciphertext']
    key = [None if ch == '?' else ord(ch)-65 for ch in job['key_mask']]
    free = [i for i, v in enumerate(key) if v is None]
    if len(key) != 26 or len(free) != 3 or sorted(route) != list(range(len(text))):
        raise ValueError('Expected a permutation and exactly three free period-26 slots')
    inverse = [0]*len(route)
    for j, i in enumerate(route):
        inverse[i] = j
    base, changes = [], []
    for i in range(len(text)):
        rank = cipher.index(text[inverse[i]])
        phase = i % 26
        values = [ord(plain[sign*(k-rank) % 26])-65 for k in range(26)]
        base.append(values[0 if key[phase] is None else key[phase]])
        if key[phase] is None:
            changes.append((i, free.index(phase), values))
    return key, free, base, changes


def checked_result(job, value, index):
    key, free, _, _ = prepare(job)
    remainder = index
    for phase in reversed(free):
        key[phase] = remainder % 26
        remainder //= 26
    plain, cipher, sign = CONVENTIONS[job['convention']]
    route, ciphertext = job['route'], job['ciphertext']
    reading = ['']*len(route)
    for j, i in enumerate(route):
        reading[i] = plain[sign*(key[i % 26]-cipher.index(ciphertext[j])) % 26]
    reading = ''.join(reading)
    encoded = ''.join(cipher[(key[i % 26]-sign*plain.index(reading[i])) % 26] for i in route)
    if encoded != ciphertext or any(reading[i-1] != ch for i, ch in job['cribs']):
        raise AssertionError('Completion fails re-encryption or known plaintext')
    if score(reading, {i-1 for i, _ in job['cribs']}) != value:
        raise AssertionError('Native factor score differs from Python score')
    return {'score': value, 'assignment_index': index, 'key': ''.join(chr(65+x) for x in key), 'reading': reading}


def run_jobs(jobs):
    if not jobs:
        raise ValueError('Expected at least one parent')
    known = {i-1 for i, _ in jobs[0]['cribs']}
    n = len(jobs[0]['ciphertext'])
    starts = [i for i in range(n-3) if any(j not in known for j in range(i, i+4))]
    weights = fourgram_table()
    lines = [str(len(weights)), ' '.join(map(str, weights)), str(len(starts)), ' '.join(map(str, starts)), str(len(jobs))]
    for job in jobs:
        if len(job['ciphertext']) != n or {i-1 for i, _ in job['cribs']} != known:
            raise ValueError('Batch requires identical lengths and known-position masks')
        _, _, base, changes = prepare(job)
        lines += [str(n), ' '.join(map(str, base)), str(len(changes))]
        lines += [' '.join(map(str, [position, variable, *values])) for position, variable, values in changes]
    binary = executable()
    native_started = perf_counter()
    result = subprocess.run([str(binary)], input='\n'.join(lines)+'\n', text=True, capture_output=True, check=True)
    native_seconds = perf_counter()-native_started
    rows = iter(result.stdout.splitlines())
    if int(next(rows)) != len(jobs):
        raise AssertionError('Wrong number of parent results')
    best = []
    for parent, job in enumerate(jobs):
        value, index = map(int, next(rows).split())
        best.append({'parent': parent, **checked_result(job, value, index)})
    top = []
    for _ in range(int(next(rows))):
        value, parent, index = map(int, next(rows).split())
        top.append({'parent': parent, **checked_result(jobs[parent], value, index)})
    if next(rows, None) is not None:
        raise AssertionError('Unexpected native output')
    return {'best_per_parent': best, 'top100': top, 'native_seconds': native_seconds}


def saved_jobs(limit=None):
    record = json.loads(DEFAULT_INPUT.with_name('keyed-spiral-periods.json').read_text())
    text, cribs = read_cribs(DEFAULT_INPUT)
    orders = list(permutations(range(8)))
    parents = record['survivors'][:limit]
    jobs = [{'ciphertext': text, 'cribs': cribs, 'route': composed_route(97, orders[p['order_index']]),
             'convention': p['convention'], 'key_mask': p['key_mask']} for p in parents]
    return jobs, [{'order_index': p['order_index'], 'convention': p['convention']} for p in parents]


def controls():
    windows = json.loads(DEFAULT_INPUT.with_name('english-windows.json').read_text())
    jobs, truths, names = [], [], []
    for trial, (name, truth) in enumerate(windows.items()):
        rng = Random(49013+trial)
        order = rng.sample(range(8), 8)
        route = composed_route(97, order)
        convention = trial % 8
        plain, cipher, sign = CONVENTIONS[convention]
        key = [rng.randrange(26) for _ in range(26)]
        ciphertext = ''.join(cipher[(key[i % 26]-sign*plain.index(truth[i])) % 26] for i in route)
        cribs = [(i, truth[i-1]) for i in list(range(22, 35))+list(range(64, 75))]
        observed = {(i-1) % 26 for i, _ in cribs}
        jobs.append({'ciphertext': ciphertext, 'cribs': cribs, 'route': route, 'convention': convention,
                     'key_mask': ''.join(chr(65+k) if i in observed else '?' for i, k in enumerate(key))})
        truths.append(truth); names.append(name)
    result = run_jobs(jobs)
    return [{'sample': name, 'seed': 49013+i, 'convention': jobs[i]['convention'],
             'truth': truth, 'truth_score': score(truth, {p-1 for p, _ in jobs[i]['cribs']}),
             'exact': best['reading'] == truth, **best}
            for i, (name, truth, best) in enumerate(zip(names, truths, result['best_per_parent']))]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--limit', type=int)
    parser.add_argument('--controls', action='store_true')
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    started = perf_counter()
    jobs, parents = saved_jobs(args.limit)
    result = run_jobs(jobs)
    result.update(parents=parents, completions=len(jobs)*26**3,
                  input_sha256=hashlib.sha256(DEFAULT_INPUT.with_name('keyed-spiral-periods.json').read_bytes()).hexdigest(),
                  model_counts_sha256=hashlib.sha256(DEFAULT_INPUT.with_name('english-fourgrams.txt').read_bytes()).hexdigest(),
                  seconds=perf_counter()-started)
    if args.controls:
        result['controls'] = controls()
    print(json.dumps({'parents': len(jobs), 'completions': result['completions'], 'seconds': result['seconds'],
                      'best': result['top100'][0]}, indent=2))
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
