"""Preserve Stage 61 prefixes and search only their remaining unary-bound tails."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
import fcntl
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory, gettempdir
from time import perf_counter

import period26_canonical as old
from period26_ranges import (WINNER, atomic_json, digest, load_checkpoint,
                             validate_ranges, verify_winner, winner_order)

SOURCE = Path(__file__).with_suffix('.cpp')
COUNTERS = ('visited', 'old_pruned', 'unary_pruned', 'shared_pruned', 'completed',
            'unary_lookups', 'shared_lookups', 'exact_lookups')
BUDGET_SECONDS = old.BUDGET_SECONDS


def file_hash(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def executable():
    target = Path(gettempdir()) / ('k4-period26-tail-' + file_hash(SOURCE)[:20])
    if not target.exists():
        with TemporaryDirectory(prefix='k4-period26-tail-') as directory:
            temporary = Path(directory) / 'engine'
            subprocess.run(['g++', '-O3', '-std=c++17', str(SOURCE), '-o', str(temporary)], check=True)
            temporary.replace(target)
    return target


def write_bytes_new(path, content):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as handle:
        handle.write(content)
        handle.flush()
        os.fsync(handle.fileno())
    descriptor = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def lock_exclusive(path, stack):
    handle = stack.enter_context(Path(path).open('a'))
    try:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError as error:
        raise RuntimeError('A checkpoint writer is still active') from error
    return handle


def pilot_ranges(ctx):
    total = ctx['orbit']['dense_ends'][-1]
    return [(i * (total - 128) // 5, i * (total - 128) // 5 + 128) for i in range(6)]


def source_plan(ctx, kind):
    if kind == 'production':
        return old.production_plan(ctx)
    if kind == 'pilot':
        return dict(version=66, kind='handoff_pilot', manifest_sha256=digest(ctx['manifest']),
                    ranges=pilot_ranges(ctx), canonical_pairs=ctx['orbit']['dense_ends'][-1])
    raise ValueError('Unknown source scope')


def rebuilt_old_context(directory, manifest):
    # The source seed is reconstructed and verified, never silently replaced.
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    seed_path = directory / 'old-seed.json'
    seed_bytes = (json.dumps(manifest['seed'], sort_keys=True) + '\n').encode()
    if seed_path.exists():
        if seed_path.read_bytes() != seed_bytes:
            raise ValueError('Previously prepared source seed differs')
    else:
        write_bytes_new(seed_path, seed_bytes)
    ctx = old.context(directory, seed_path)
    if ctx['manifest'] != manifest:
        raise ValueError('Old manifest does not match current pinned sources and inputs')
    return ctx


def snapshot(source_directory, snapshot_directory, kind='production'):
    """Copy checkpoints only while every source writer lock is held; never stop one."""
    source_directory, snapshot_directory = Path(source_directory), Path(snapshot_directory)
    if snapshot_directory.exists():
        raise ValueError('Snapshot destination already exists')
    with ExitStack() as stack:
        for index in range(6):
            lock_exclusive(source_directory / 'ranges' / f'range-{index}.json.lock', stack)
        plan_path = source_directory / 'run-plan.json'
        plan = load_checkpoint(plan_path)
        paths = [source_directory / 'ranges' / f'range-{i}.json' for i in range(6)]
        states = [load_checkpoint(path) for path in paths]
        with TemporaryDirectory(prefix='k4-tail-snapshot-validation-') as temporary:
            ctx = rebuilt_old_context(temporary, states[0]['manifest'])
            if digest(plan) != digest(source_plan(ctx, kind)):
                raise ValueError('Source plan has an unrecognized or altered range set')
            ranges = [tuple(pair) for pair in plan['ranges']]
            for state, (start, end) in zip(states, ranges):
                old.validate_state(state, ctx, start, end)
            input_path = source_directory / ctx['input_path'].name
            if file_hash(input_path) != ctx['manifest']['input_sha256']:
                raise ValueError('Source canonical input changed')
            content = {'old-run-plan.json': plan_path.read_bytes(), 'canonical-input.txt': input_path.read_bytes()}
            content.update({f'prefixes/range-{i}.json': path.read_bytes() for i, path in enumerate(paths)})
            # Locks protect all six checkpoints throughout validation and copying.
            for name, value in content.items():
                write_bytes_new(snapshot_directory / name, value)
            metadata = dict(version=66, kind=kind,
                            file_sha256={name: sha256(value).hexdigest() for name, value in content.items()},
                            old_manifest=ctx['manifest'], ranges=ranges,
                            next_ordinals=[s['next'] for s in states],
                            scope_size=sum(end - start for start, end in ranges))
            atomic_json(snapshot_directory / 'snapshot.json', metadata)
    return metadata


def read_evidence(directory, validation_directory):
    directory = Path(directory)
    metadata = load_checkpoint(directory / 'snapshot.json')
    expected_names = {'old-run-plan.json', 'canonical-input.txt',
                      *(f'prefixes/range-{i}.json' for i in range(6))}
    if set(metadata['file_sha256']) != expected_names:
        raise ValueError('Snapshot file set differs from the six-prefix protocol')
    for name, expected in metadata['file_sha256'].items():
        if file_hash(directory / name) != expected:
            raise ValueError('Immutable prefix evidence changed: ' + name)
    ctx = rebuilt_old_context(validation_directory, metadata['old_manifest'])
    plan = load_checkpoint(directory / 'old-run-plan.json')
    if digest(plan) != digest(source_plan(ctx, metadata['kind'])):
        raise ValueError('Snapshot source plan changed')
    ranges = [tuple(pair) for pair in plan['ranges']]
    if ranges != [tuple(pair) for pair in metadata['ranges']]:
        raise ValueError('Snapshot ranges differ from its source plan')
    scope_size = validate_ranges(ranges, ctx['orbit']['dense_ends'][-1])
    if scope_size != metadata['scope_size']:
        raise ValueError('Snapshot scope size differs')
    if metadata['file_sha256']['canonical-input.txt'] != ctx['manifest']['input_sha256']:
        raise ValueError('Snapshot input differs from the original manifest')
    states = [load_checkpoint(directory / 'prefixes' / f'range-{i}.json') for i in range(6)]
    for state, (start, end) in zip(states, ranges):
        old.validate_state(state, ctx, start, end)
    if [s['next'] for s in states] != metadata['next_ordinals']:
        raise ValueError('Snapshot cursors differ from the original checkpoints')
    if metadata['kind'] == 'production':
        if scope_size != ctx['orbit']['dense_ends'][-1] or ranges[0][0] != 0:
            raise ValueError('Production evidence does not cover the complete declared census')
    return ctx, metadata, states


def context(directory):
    directory = Path(directory)
    ctx, evidence, prefixes = read_evidence(directory / 'evidence', directory / 'old-context')
    seed = min((s['best'] for s in prefixes), key=winner_order)
    seed = old.canonical_seed(seed, ctx, ctx['orbit'])
    verify_winner(seed, ctx)
    new_sources = ('period26_tail.py', 'period26_tail.cpp', 'period26_unary_bound.py', 'period26_unary_bound.cpp')
    manifest = dict(version=66, old_manifest=ctx['manifest'], snapshot=evidence,
                    snapshot_file_sha256=file_hash(directory / 'evidence' / 'snapshot.json'),
                    input_sha256=ctx['manifest']['input_sha256'],
                    seed=seed, total_pairs=ctx['orbit']['dense_ends'][-1],
                    source_hashes={name: file_hash(Path(__file__).with_name(name)) for name in new_sources})
    ctx.update(manifest=manifest, prefixes=prefixes, evidence=evidence, binary=executable())
    return ctx


def tail_plan(ctx):
    tails = [(s['next'], s['end']) for s in ctx['prefixes']]
    return dict(version=66, manifest_sha256=digest(ctx['manifest']), kind=ctx['evidence']['kind'],
                original_ranges=ctx['evidence']['ranges'], tails=tails,
                scope_size=ctx['evidence']['scope_size'], workers=6,
                chunk_size=100000 if ctx['evidence']['kind'] == 'production' else 32,
                maximum_execution_seconds=BUDGET_SECONDS,
                seed_policy='one verified frozen global prefix incumbent, then independent monotonic shard incumbents')


def prepare(snapshot_directory, directory):
    snapshot_directory, directory = Path(snapshot_directory), Path(directory)
    if directory.exists():
        raise ValueError('Fresh handoff destination required')
    with TemporaryDirectory(prefix='k4-tail-prepare-validation-') as temporary:
        _, metadata, _ = read_evidence(snapshot_directory, temporary)
    for name in (*metadata['file_sha256'], 'snapshot.json'):
        write_bytes_new(directory / 'evidence' / name, (snapshot_directory / name).read_bytes())
    ctx = context(directory)
    plan = tail_plan(ctx)
    atomic_json(directory / 'run-plan.json', plan)
    return ctx, plan


def validate_chunk(row, start, end):
    if (row['start'], row['end'], row['visited']) != (start, end, end - start):
        raise ValueError('Tail chunk coverage mismatch')
    if any(type(row[key]) is not int or row[key] < 0 for key in COUNTERS):
        raise ValueError('Invalid tail counter')
    if sum(row[key] for key in ('old_pruned', 'unary_pruned', 'shared_pruned', 'completed')) != row['visited']:
        raise ValueError('Tail pruning accounting mismatch')
    if row['unary_lookups'] != (row['visited'] - row['old_pruned']) * 2028:
        raise ValueError('Unary factor accounting mismatch')
    if row['shared_lookups'] != (row['visited'] - row['old_pruned'] - row['unary_pruned']) * 11076:
        raise ValueError('Shared factor accounting mismatch')
    if row['exact_lookups'] != row['completed'] * 146276:
        raise ValueError('Exact factor accounting mismatch')


def check_advance(row, seed, ctx, start, end):
    verify_winner(row, ctx)
    winner = {key: row[key] for key in WINNER}
    if winner_order(winner) > winner_order(seed):
        raise ValueError('Tail incumbent regressed')
    if winner != seed and not old.in_dense_range(row['ordinal'], start, end, ctx):
        raise ValueError('Changed tail incumbent lies outside its new chunk')


def native_chunk(ctx, start, end, seed, timeout=None):
    command = [str(ctx['binary']), str(ctx['input_path']), str(start), str(end)]
    command += [str(seed[key]) for key in ('score', 'ordinal', 'plaintext_id', 'ciphertext_id', 'assignment_index')]
    process = subprocess.run(command, capture_output=True, text=True, check=True, timeout=timeout)
    row = json.loads(process.stdout)
    validate_chunk(row, start, end)
    check_advance(row, seed, ctx, start, end)
    return row


def validate_state(state, ctx, start, end):
    if state['manifest'] != ctx['manifest'] or (state['start'], state['end']) != (start, end):
        raise ValueError('Tail checkpoint manifest or range mismatch')
    cursor, best = start, ctx['manifest']['seed']
    for row in state['chunks']:
        if not cursor < row['end'] <= end:
            raise ValueError('Tail chunk lies outside the remaining range')
        validate_chunk(row, cursor, row['end'])
        check_advance(row, best, ctx, cursor, row['end'])
        best = {key: row[key] for key in WINNER}
        cursor = row['end']
    if state['next'] != cursor or state['best'] != best:
        raise ValueError('Tail cursor or incumbent differs from its chunk chain')
    verify_winner(best, ctx)


def run_range(ctx, start, end, path, chunk_size=100000, max_chunks=None, deadline=None):
    if chunk_size < 1 or not 0 <= start <= end <= ctx['manifest']['total_pairs']:
        raise ValueError('Invalid tail range or chunk size')
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with ExitStack() as stack:
        lock_exclusive(path.with_suffix(path.suffix + '.lock'), stack)
        if file_hash(ctx['input_path']) != ctx['manifest']['input_sha256']:
            raise ValueError('Tail native input changed')
        if path.exists():
            state = load_checkpoint(path)
            validate_state(state, ctx, start, end)
        else:
            state = dict(manifest=ctx['manifest'], start=start, end=end, next=start,
                         best=ctx['manifest']['seed'], chunks=[])
            atomic_json(path, state)
        completed = 0
        while state['next'] < end and (max_chunks is None or completed < max_chunks):
            begin, finish = state['next'], min(end, state['next'] + chunk_size)
            remaining = None if deadline is None else deadline - perf_counter()
            if remaining is not None and remaining <= 0:
                break
            try:
                row = native_chunk(ctx, begin, finish, state['best'], timeout=remaining)
            except subprocess.TimeoutExpired:
                break
            state['chunks'].append(row)
            state['next'] = finish
            state['best'] = {key: row[key] for key in WINNER}
            atomic_json(path, state)
            completed += 1
        return state


def summarize(ctx, states):
    if len(states) != 6:
        raise ValueError('Exactly six tail states are required')
    old_counts = {key: 0 for key in old.COUNTERS}
    new_counts = {key: 0 for key in COUNTERS}
    intervals, cursors = [], []
    for prefix, state in zip(ctx['prefixes'], states):
        start, split, end = prefix['start'], prefix['next'], prefix['end']
        validate_state(state, ctx, split, end)
        for row in prefix['chunks']:
            for key in old_counts:
                old_counts[key] += row[key]
        for row in state['chunks']:
            for key in new_counts:
                new_counts[key] += row[key]
        if start < split:
            intervals.append((start, split))
        if split < state['next']:
            intervals.append((split, state['next']))
        cursors.append(state['next'])
    # This checks actual covered intervals, not merely the declared tail endpoints.
    interval_count = validate_ranges(intervals, ctx['manifest']['total_pairs']) if intervals else 0
    covered = old_counts['visited'] + new_counts['visited']
    if interval_count != covered:
        raise ValueError('Prefix/tail union and counters disagree')
    complete = all(s['next'] == s['end'] for s in states)
    if complete and covered != ctx['evidence']['scope_size']:
        raise ValueError('Complete tail states do not close the declared scope')
    full = complete and ctx['evidence']['kind'] == 'production'
    if full:
        if covered != ctx['manifest']['total_pairs'] or intervals[0][0] != 0 or intervals[-1][1] != covered:
            raise ValueError('Full coverage has a gap or wrong endpoint')
        if any(a[1] != b[0] for a, b in zip(intervals, intervals[1:])):
            raise ValueError('Full coverage contains a gap')
    best = min((s['best'] for s in states), key=winner_order)
    result = dict(scope_complete=complete, complete_full_census=full,
                  covered_canonical_pairs=covered, scope_size=ctx['evidence']['scope_size'],
                  total_canonical_pairs=ctx['manifest']['total_pairs'], next_ordinals=cursors,
                  old_prefix_counters=old_counts, new_tail_counters=new_counts,
                  best=best, verified_best=verify_winner(best, ctx),
                  manifest_sha256=digest(ctx['manifest']))
    if full:
        result['represented_full_labels'] = ctx['orbit']['full_ends'][-1]
    return result


def progress(ctx, directory):
    directory = Path(directory)
    plan = load_checkpoint(directory / 'run-plan.json')
    if digest(plan) != digest(tail_plan(ctx)):
        raise ValueError('Prepared tail plan changed')
    states = []
    for index, (start, end) in enumerate(plan['tails']):
        path = directory / 'ranges' / f'range-{index}.json'
        states.append(load_checkpoint(path) if path.exists() else
                      dict(manifest=ctx['manifest'], start=start, end=end, next=start,
                           best=ctx['manifest']['seed'], chunks=[]))
    return summarize(ctx, states)


def execute(ctx, plan, directory, seconds=BUDGET_SECONDS):
    if digest(plan) != digest(tail_plan(ctx)):
        raise ValueError('Tail plan differs from frozen inputs')
    if not 0 < seconds <= BUDGET_SECONDS:
        raise ValueError('Execution budget must be positive and at most eight hours')
    directory = Path(directory)
    began = perf_counter()
    deadline = began + seconds
    def worker(item):
        index, (start, end) = item
        return run_range(ctx, start, end, directory / 'ranges' / f'range-{index}.json',
                         chunk_size=plan['chunk_size'], deadline=deadline)
    with ThreadPoolExecutor(max_workers=plan['workers']) as pool:
        states = list(pool.map(worker, enumerate(plan['tails'])))
    result = summarize(ctx, states)
    result.update(wall_seconds=perf_counter() - began, execution_budget_seconds=seconds)
    atomic_json(directory / 'run-status.json', result)
    return result


def pilot(directory):
    directory = Path(directory)
    if directory.exists():
        raise ValueError('Fresh pilot directory required')
    began = perf_counter()
    source_directory = directory / 'source'
    ctx = old.context(source_directory)
    plan = source_plan(ctx, 'pilot')
    atomic_json(source_directory / 'run-plan.json', plan)
    prefixes = []
    for index, (start, end) in enumerate(plan['ranges']):
        prefixes.append(old.run_range(ctx, start, end, source_directory / 'ranges' / f'range-{index}.json',
                                      chunk_size=32, max_chunks=1))
    snapshot_directory = directory / 'snapshot'
    metadata = snapshot(source_directory, snapshot_directory, 'pilot')
    tail_directory = directory / 'tail'
    tail_ctx, new_plan = prepare(snapshot_directory, tail_directory)
    result = execute(tail_ctx, new_plan, tail_directory, seconds=60)
    references = []
    for start, end in new_plan['tails']:
        references.append(old.native_chunk(ctx, start, end, tail_ctx['manifest']['seed']))
    reference_best = min((r for r in references), key=winner_order)
    if {key: reference_best[key] for key in WINNER} != result['best']:
        raise AssertionError('Old engine and unary tails disagree on final winner')
    if not result['scope_complete'] or result['complete_full_census']:
        raise AssertionError('Bounded pilot coverage misreported')
    if sum(r['visited'] for r in references) != result['new_tail_counters']['visited']:
        raise AssertionError('Reference tail coverage differs')
    return dict(scope='six fixed 128-label ranges; 32-label old prefixes plus new unary tails; no production handoff',
                snapshot=metadata, plan=new_plan, manifest=tail_ctx['manifest'],
                result=result, old_tail_reference=references,
                source_files_unchanged=all(file_hash(source_directory / ('run-plan.json' if name == 'old-run-plan.json'
                    else ctx['input_path'].name if name == 'canonical-input.txt' else name.replace('prefixes/', 'ranges/'))) == value
                    for name, value in metadata['file_sha256'].items()),
                seconds=perf_counter() - began)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('snapshot', 'prepare', 'pilot', 'run', 'progress', 'finalize'))
    parser.add_argument('--directory', type=Path)
    parser.add_argument('--source-directory', type=Path)
    parser.add_argument('--snapshot-directory', type=Path)
    parser.add_argument('--seconds', type=float, default=BUDGET_SECONDS)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    if args.action == 'snapshot':
        if args.source_directory is None or args.snapshot_directory is None:
            parser.error('snapshot requires --source-directory and --snapshot-directory')
        result = snapshot(args.source_directory, args.snapshot_directory)
    elif args.action == 'prepare':
        if args.snapshot_directory is None or args.directory is None:
            parser.error('prepare requires --snapshot-directory and --directory')
        _, result = prepare(args.snapshot_directory, args.directory)
    else:
        if args.directory is None:
            parser.error('action requires --directory')
        if args.action == 'pilot':
            result = pilot(args.directory)
        else:
            ctx = context(args.directory)
            if args.action == 'run':
                result = execute(ctx, load_checkpoint(args.directory / 'run-plan.json'), args.directory, args.seconds)
            else:
                result = progress(ctx, args.directory)
                if args.action == 'finalize' and not result['complete_full_census']:
                    raise ValueError('Cannot finalize incomplete or pilot coverage')
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
