"""Durable exact completion of the frozen progressive length-24 parent order."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import fcntl
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from time import perf_counter

from english_model import DATA
from fourgram_model import fourgram_table, score
from period24_keyword_completion import checked_result, executable, prepare
from period26_bound import source_data
from period26_ranges import atomic_json, digest, load_checkpoint
from progressive23_completion import verify_original
from progressive24_pilot import corrected_job
from progressive_long_catalogue import LongBatch, summarize

BUDGET_SECONDS = 900
CHUNK_SIZE = 32


def context():
    ciphertext, cribs, alphabets, _, _ = source_data()
    census_path = DATA/'progressive-long-catalogue.json'
    census = json.loads(census_path.read_text())
    if not census['complete']:
        raise ValueError('Incomplete parent census')
    batch = LongBatch(ciphertext, cribs, alphabets)
    try:
        raw = batch.request(24, perf_counter()+120)
    finally:
        batch.close()
    periodic = json.loads((DATA/'periodic-keyword-alphabets.json').read_text())
    checked = summarize(raw, ciphertext, cribs, alphabets, periodic)
    expected = next(row for row in census['periods'] if row['period']==24)
    if checked['drifts'] != expected['drifts'] or checked['free_slots'] != list(range(10, 15)):
        raise ValueError('Parent census changed')
    parents = [(row['drift'], a, b) for row in raw['drifts'] for left, right in row['matches']
               for a in raw['plain_groups'][left] for b in raw['cipher_groups'][right]]
    if len(parents)!=15224 or len(set(parents))!=15224:
        raise ValueError('Unexpected parent scope')
    order_hash = sha256(''.join(f'{i},{d},{a},{b}\n' for i, (d, a, b) in enumerate(parents)).encode('ascii')).hexdigest()
    pilot_path = DATA/'progressive24-pilot.json'
    pilot = json.loads(pilot_path.read_text())
    if order_hash != pilot['parent_order_sha256']:
        raise ValueError('Parent order differs from the audited pilot')
    names = ('progressive24_run.py', 'progressive24_pilot.py', 'progressive23_completion.py',
             'progressive_long_catalogue.py', 'progressive_long_catalogue.cpp', 'progressive_catalogue_batch.py',
             'progressive_catalogue.py', 'period24_keyword_completion.py', 'period24_complete.cpp',
             'period26_ranges.py', 'period26_bound.py', 'periodic_keyword_alphabets.py',
             'keyword_wheels.py', 'fourgram_model.py', 'english_model.py', 'periods.py')
    manifest = dict(version=75, parents=15224, parent_order_sha256=order_hash,
                    catalogue_sha256=census['catalogue_sha256'], reference_sha256=census['reference_sha256'],
                    vocabulary_sha256=census['vocabulary_sha256'],
                    census_sha256=sha256(census_path.read_bytes()).hexdigest(),
                    pilot_sha256=sha256(pilot_path.read_bytes()).hexdigest(),
                    model_counts_sha256=sha256((DATA/'english-fourgrams.txt').read_bytes()).hexdigest(),
                    source_hashes={name: sha256(Path(__file__).with_name(name).read_bytes()).hexdigest() for name in names},
                    objective='fixed integer fourgram sum excluding wholly public-crib windows',
                    tie_order='score descending, parent ordinal, assignment index')
    known = {i-1 for i, _ in cribs}
    starts = [i for i in range(94) if any(j not in known for j in range(i, i+4))]
    weights = fourgram_table()
    header = ['TEXT', str(len(weights)), ' '.join(map(str, weights)), str(len(starts)), ' '.join(map(str, starts))]
    return dict(ciphertext=ciphertext, cribs=cribs, alphabets=alphabets, parents=parents,
                manifest=manifest, manifest_hash=digest(manifest), native_header=header, binary=executable())


def production_plan(ctx):
    total = len(ctx['parents'])
    return dict(version=1, manifest=ctx['manifest'], manifest_sha256=ctx['manifest_hash'],
                ranges=[[i*total//6, (i+1)*total//6] for i in range(6)], workers=6,
                chunk_size=CHUNK_SIZE, execution_budget_seconds=BUDGET_SECONDS)


def prepare_plan(ctx, directory):
    path = Path(directory)/'run-plan.json'
    plan = production_plan(ctx)
    if path.exists():
        if load_checkpoint(path) != plan:
            raise ValueError('Existing run plan differs from current inputs')
    else:
        atomic_json(path, plan)
    return plan


def parent(ctx, ordinal):
    drift, a, b = ctx['parents'][ordinal]
    return dict(ordinal=ordinal, drift=drift, plaintext_id=a, ciphertext_id=b,
                plain_alphabet=ctx['alphabets'][a], cipher_alphabet=ctx['alphabets'][b])


def validate_record(ctx, row, ordinal):
    expected = parent(ctx, ordinal)
    if any(row.get(key) != value for key, value in expected.items()):
        raise ValueError('Saved result has the wrong parent identity')
    key = row['key']
    if len(key)!=24 or any(not isinstance(value, int) or not 0 <= value < 26 for value in key):
        raise ValueError('Invalid complete primer')
    assignment = 0
    for phase in range(10, 15):
        assignment = 26*assignment+key[phase]
    if row['assignment_index'] != assignment:
        raise ValueError('Assignment index differs from the complete primer')
    verify_original(row, ctx['ciphertext'], ctx['cribs'], expected['plain_alphabet'], expected['cipher_alphabet'], expected['drift'])
    if score(row['reading'], {i-1 for i, _ in ctx['cribs']}) != row['score']:
        raise ValueError('Saved score differs from independent rescoring')
    if row['transitions'] != 932230 or row['factor_evaluations'] != 3802076:
        raise ValueError('Saved optimizer counters differ from the fixed scope')


def compute_chunk(ctx, start, end, deadline):
    labels = [parent(ctx, ordinal) for ordinal in range(start, end)]
    jobs = [corrected_job(ctx['ciphertext'], ctx['cribs'], row['plain_alphabet'], row['cipher_alphabet'], row['drift'])
            for row in labels]
    lines = [*ctx['native_header'], str(len(jobs))]
    for job in jobs:
        free, base, changes = prepare(job)
        lines += [f'{len(base)} {len(free)}', ' '.join(map(str, base)), str(len(changes))]
        lines += [' '.join(map(str, [position, variable, *letters])) for position, variable, letters in changes]
    remaining = deadline-perf_counter()
    if remaining <= 0:
        raise subprocess.TimeoutExpired(str(ctx['binary']), 0)
    began = perf_counter()
    process = subprocess.run([str(ctx['binary'])], input='\n'.join(lines)+'\n', text=True,
                             capture_output=True, check=True, timeout=remaining)
    rows = process.stdout.splitlines()
    if len(rows)!=len(jobs):
        raise ValueError('Native output count differs from the chunk scope')
    records = []
    for label, job, output in zip(labels, jobs, rows):
        row = dict(label, **checked_result(job, list(map(int, output.split()))))
        validate_record(ctx, row, label['ordinal'])
        records.append(row)
    return dict(manifest_sha256=ctx['manifest_hash'], start=start, end=end, records=records,
                native_process_seconds=perf_counter()-began)


def validate_chunk(ctx, chunk, start, end):
    if chunk.get('manifest_sha256') != ctx['manifest_hash'] or (chunk.get('start'), chunk.get('end')) != (start, end):
        raise ValueError('Chunk manifest or range mismatch')
    if len(chunk['records']) != end-start:
        raise ValueError('Chunk result count differs from its coverage')
    for ordinal, row in zip(range(start, end), chunk['records']):
        validate_record(ctx, row, ordinal)


def chunk_name(start, end):
    return f'chunk-{start:08d}-{end:08d}.json'


def validate_cursor(ctx, state, directory, start, end):
    if state.get('manifest_sha256') != ctx['manifest_hash'] or (state.get('start'), state.get('end')) != (start, end):
        raise ValueError('Cursor manifest or range mismatch')
    cursor = start
    for reference in state['chunks']:
        finish = reference['end']
        if not cursor < finish <= end or reference['start'] != cursor:
            raise ValueError('Cursor history has a gap or overlap')
        expected_name = chunk_name(cursor, finish)
        if reference['file'] != expected_name:
            raise ValueError('Unexpected chunk filename')
        chunk = load_checkpoint(Path(directory)/expected_name)
        if digest(chunk) != reference['sha256']:
            raise ValueError('Immutable chunk checksum differs from cursor')
        validate_chunk(ctx, chunk, cursor, finish)
        cursor = finish
    if state['next'] != cursor:
        raise ValueError('Cursor does not match contiguous completed chunks')


def run_range(ctx, start, end, directory, deadline, chunk_size=CHUNK_SIZE, max_chunks=None):
    if not 0 <= start <= end <= len(ctx['parents']) or chunk_size < 1:
        raise ValueError('Invalid partition or chunk size')
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory/'cursor.json'
    with (directory/'writer.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError('Partition already has an exclusive writer') from error
        if path.exists():
            state = load_checkpoint(path)
            validate_cursor(ctx, state, directory, start, end)
        else:
            state = dict(manifest_sha256=ctx['manifest_hash'], start=start, end=end, next=start, chunks=[])
            atomic_json(path, state)
        done = 0
        while state['next'] < end and (max_chunks is None or done < max_chunks):
            begin = state['next']
            finish = min(end, begin+chunk_size)
            name = chunk_name(begin, finish)
            destination = directory/name
            if destination.exists():
                # Recover a verified chunk saved before a crash between the
                # chunk commit and cursor commit; never overwrite its bytes.
                chunk = load_checkpoint(destination)
                validate_chunk(ctx, chunk, begin, finish)
            else:
                if perf_counter() >= deadline:
                    break
                try:
                    chunk = compute_chunk(ctx, begin, finish, deadline)
                except subprocess.TimeoutExpired:
                    break
                atomic_json(destination, chunk)
            state['chunks'].append(dict(start=begin, end=finish, file=name, sha256=digest(chunk)))
            state['next'] = finish
            atomic_json(path, state)
            done += 1
        return state


def merge(ctx, states, ranges, directories):
    if len(states)!=len(ranges) or len(directories)!=len(ranges):
        raise ValueError('Wrong partition count')
    previous = None
    records = []
    for state, (start, end), directory in zip(states, ranges, directories):
        if previous is not None and start != previous:
            raise ValueError('Partitions do not form contiguous exact coverage')
        validate_cursor(ctx, state, directory, start, end)
        if state['next'] != end:
            raise ValueError('Cannot merge an incomplete partition')
        for reference in state['chunks']:
            records.extend(load_checkpoint(Path(directory)/reference['file'])['records'])
        previous = end
    if [row['ordinal'] for row in records] != list(range(ranges[0][0], ranges[-1][1])):
        raise ValueError('Final records have duplicate or missing parent ordinals')
    return sorted(records, key=lambda row: (-row['score'], row['ordinal'], row['assignment_index']))


def execute(ctx, plan, directory, seconds=BUDGET_SECONDS):
    if plan != production_plan(ctx):
        raise ValueError('Run plan differs from the frozen scope')
    if not 0 < seconds <= BUDGET_SECONDS:
        raise ValueError('Execution budget must be positive and at most15minutes')
    directory = Path(directory)
    began = perf_counter()
    deadline = began+seconds
    paths = [directory/f'partition-{i}' for i in range(6)]
    def worker(item):
        i, (start, end) = item
        return run_range(ctx, start, end, paths[i], deadline, chunk_size=plan['chunk_size'])
    with ThreadPoolExecutor(max_workers=6) as pool:
        states = list(pool.map(worker, enumerate(plan['ranges'])))
    complete = all(state['next']==state['end'] for state in states)
    result = dict(status='complete' if complete else 'budget_exhausted', manifest_sha256=ctx['manifest_hash'],
                  covered_parents=sum(state['next']-state['start'] for state in states), parent_count=15224,
                  next_ordinals=[state['next'] for state in states], execution_budget_seconds=seconds,
                  execution_wall_seconds=perf_counter()-began)
    if complete:
        records = merge(ctx, states, plan['ranges'], paths)
        if len(records)!=15224:
            raise ValueError('Final scope is incomplete')
        artifact = dict(manifest=ctx['manifest'], parent_count=len(records), implicit_completions=len(records)*26**5,
                        records=records, best=records[0], distinct_readings=len({row['reading'] for row in records}))
        final_path = directory/'complete-results.json'
        if final_path.exists():
            if load_checkpoint(final_path) != artifact:
                raise ValueError('Existing final artifact differs from validated completion')
        else:
            atomic_json(final_path, artifact)
        result.update(best=records[0], complete_results_sha256=digest(artifact))
    atomic_json(directory/'run-status.json', result)
    return result



def pilot(ctx, directory):
    directory = Path(directory)
    if any(directory.glob('partition-*')):
        raise ValueError('The bounded pilot requires a fresh directory')
    plan = prepare_plan(ctx, directory)
    ranges = [(start, start+4) for start, _ in plan['ranges']]
    paths = [directory/f'partition-{i}' for i in range(6)]
    began = perf_counter()
    def first(item):
        i, (start, end) = item
        return run_range(ctx, start, end, paths[i], perf_counter()+60, chunk_size=2, max_chunks=1)
    with ThreadPoolExecutor(max_workers=6) as pool:
        partial = list(pool.map(first, enumerate(ranges)))
    if any(state['next'] != start+2 for state, (start, _) in zip(partial, ranges)):
        raise AssertionError('Pilot interruption did not leave the declared prefixes')
    def resume(item):
        i, (start, end) = item
        return run_range(ctx, start, end, paths[i], perf_counter()+60, chunk_size=2)
    with ThreadPoolExecutor(max_workers=6) as pool:
        completed = list(pool.map(resume, enumerate(ranges)))
    rows = []
    for state, bounds, path in zip(completed, ranges, paths):
        rows.extend(merge(ctx, [state], [bounds], [path]))
    rows.sort(key=lambda row: row['ordinal'])
    # Independent batch orchestration through the unchanged Stage55 helper.
    from period24_keyword_completion import run_jobs
    jobs = [corrected_job(ctx['ciphertext'], ctx['cribs'], row['plain_alphabet'],
                          row['cipher_alphabet'], row['drift']) for row in rows]
    reference, reference_seconds = run_jobs(jobs)
    for row, other in zip(rows, reference):
        if any(row[key] != value for key, value in other.items()):
            raise AssertionError('Resumed chunks disagree with the independent batch helper')
    return dict(scope='six four-parent ranges, interrupted after two parents then resumed; no full run',
                manifest=ctx['manifest'], production_plan=plan, ranges=ranges,
                partial_next=[state['next'] for state in partial], final_next=[state['next'] for state in completed],
                completed_parents=len(rows), records=rows, seconds=perf_counter()-began,
                reference_native_seconds=reference_seconds,
                checkpoint_bytes=sum(path.stat().st_size for path in directory.rglob('*.json')))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'pilot', 'run'))
    parser.add_argument('--directory', type=Path, required=True)
    parser.add_argument('--seconds', type=float, default=BUDGET_SECONDS)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    ctx = context()
    if args.action == 'prepare':
        result = prepare_plan(ctx, args.directory)
    elif args.action == 'pilot':
        result = pilot(ctx, args.directory)
    else:
        result = execute(ctx, load_checkpoint(args.directory/'run-plan.json'), args.directory, args.seconds)
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
