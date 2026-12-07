"""Certified reversal quotient and deadline-aware production range controller."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import fcntl
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory, gettempdir
from time import perf_counter

from english_model import DATA
from fourgram_model import fourgram_table
import period26_ranges as original
from period26_ranges import (COUNTERS, WINNER, atomic_json, digest, load_checkpoint,
                             validate_ranges, verify_winner, winner_order)
from period26_orbits import certify, dense_ordinal, mate_ordinal, original_ordinal

SOURCE = Path(__file__).with_suffix('.cpp')
BUDGET_SECONDS = 8*60*60


def executable():
    target = Path(gettempdir()) / ('k4-period26-canonical-' + sha256(SOURCE.read_bytes()).hexdigest()[:20])
    if not target.exists():
        with TemporaryDirectory(prefix='k4-period26-canonical-') as directory:
            temporary = Path(directory)/'engine'
            subprocess.run(['g++', '-O3', '-std=c++17', str(SOURCE), '-o', str(temporary)], check=True)
            temporary.replace(target)
    return target


def canonical_seed(record, ctx, orbit):
    verified = verify_winner(record, ctx)
    mate = mate_ordinal(record['ordinal'], ctx['alphabets'], ctx['groups'], orbit)
    if mate < record['ordinal']:
        a = record['assignment_index']
        values = [(-value)%26 for value in (a//676, a//26%26, a%26)]
        record = dict(ordinal=mate, plaintext_id=orbit['reverse'][record['plaintext_id']],
                      ciphertext_id=orbit['reverse'][record['ciphertext_id']], score=record['score'],
                      assignment_index=values[0]*676+values[1]*26+values[2])
        mirrored = verify_winner(record, ctx)
        if mirrored['reading'] != verified['reading'] or mirrored['key'] != [(-x)%26 for x in verified['key']]:
            raise AssertionError('Reversal does not preserve the complete reading')
    if dense_ordinal(record['ordinal'], orbit) is None:
        raise AssertionError('Seed is not canonical')
    return {key: record[key] for key in WINNER}


def context(directory, seed_path=None):
    ctx = original.context(directory)
    original_input = ctx['input_path']
    orbit = certify(ctx['alphabets'], ctx['groups'])
    seed = canonical_seed(ctx['manifest']['seed'], ctx, orbit)
    if seed_path is not None:
        supplied = json.loads(Path(seed_path).read_text())
        supplied = canonical_seed(supplied, ctx, orbit)
        seed = min((seed, supplied), key=winner_order)
    known = {position-1 for position, _ in ctx['cribs']}
    starts = [i for i in range(94) if any(j not in known for j in range(i, i+4))]
    lines = [' '.join(map(str, fourgram_table())), str(len(starts)), ' '.join(map(str, starts)),
             ctx['ciphertext'], str(len(ctx['cribs']))]
    lines += [f'{position-1} {letter}' for position, letter in ctx['cribs']]
    lines += [str(len(ctx['alphabets'])), *ctx['alphabets'], str(len(orbit['canonical']))]
    for row in orbit['canonical']:
        lines += [f"{len(row['plain'])} {len(row['cipher'])} {row['original_start']}",
                  ' '.join(map(str, row['plain'])), ' '.join(map(str, row['plain_slots'])),
                  ' '.join(map(str, row['cipher']))]
    content = ('\n'.join(lines)+'\n').encode('ascii')
    input_hash = sha256(content).hexdigest()
    path = Path(directory)/('canonical-input-'+input_hash+'.txt')
    if path.exists():
        if sha256(path.read_bytes()).hexdigest() != input_hash:
            raise ValueError('Canonical input file is corrupt')
    else:
        # The run directory is prepared before workers start. A partial input
        # after interruption is rejected by its content hash on the next run.
        with path.open('xb') as handle:
            handle.write(content)
    manifest = dict(ctx['manifest'], version=61, input_sha256=input_hash,
                    full_pairs=orbit['full_ends'][-1], total_pairs=orbit['dense_ends'][-1],
                    orbit_certificate=orbit['certificate'], seed=seed)
    manifest['source_hashes'] = dict(manifest['source_hashes'])
    for name in ('period26_canonical.py', 'period26_canonical.cpp', 'period26_orbits.py'):
        manifest['source_hashes'][name] = sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
    ctx.update(manifest=manifest, input_path=path, orbit=orbit, binary=executable(), original_input=original_input)
    return ctx


def in_dense_range(ordinal, start, end, ctx):
    dense = dense_ordinal(ordinal, ctx['orbit'])
    return dense is not None and start <= dense < end


def native_chunk(ctx, start, end, seed, timeout=None):
    command = [str(ctx['binary']), str(ctx['input_path']), str(start), str(end)]
    command += [str(seed[key]) for key in ('score', 'ordinal', 'plaintext_id', 'ciphertext_id', 'assignment_index')]
    process = subprocess.run(command, capture_output=True, text=True, check=True, timeout=timeout)
    row = json.loads(process.stdout)
    validate_chunk(row, start, end)
    verify_winner(row, ctx)
    if winner_order(row) > winner_order(seed):
        raise ValueError('Native output loses the supplied incumbent')
    if row['ordinal'] != seed['ordinal'] and not in_dense_range(row['ordinal'], start, end, ctx):
        raise ValueError('Native winner is outside the supplied range')
    return row


def validate_chunk(row, start, end):
    if (row['start'], row['end'], row['visited']) != (start, end, end-start):
        raise ValueError('Chunk coverage mismatch')
    if any(not isinstance(row[key], int) or row[key] < 0 for key in COUNTERS):
        raise ValueError('Invalid chunk counter')
    if row['old_pruned']+row['shared_pruned']+row['completed'] != row['visited']:
        raise ValueError('Chunk accounting mismatch')
    if row['shared_lookups'] != (row['visited']-row['old_pruned'])*11076 or row['exact_lookups'] != row['completed']*146276:
        raise ValueError('Factor accounting mismatch')


def validate_state(state, ctx, start, end):
    if state['manifest'] != ctx['manifest'] or (state['start'], state['end']) != (start, end):
        raise ValueError('Checkpoint input or range mismatch')
    cursor = start
    best = ctx['manifest']['seed']
    for row in state['chunks']:
        validate_chunk(row, cursor, row['end'])
        if row['end'] > end or row['end'] <= cursor:
            raise ValueError('Checkpoint chunk outside range')
        verify_winner(row, ctx)
        if row['ordinal'] != best['ordinal'] and not in_dense_range(row['ordinal'], start, row['end'], ctx):
            raise ValueError('Checkpoint winner is outside covered scope')
        if winner_order(row) > winner_order(best):
            raise ValueError('Checkpoint incumbent regressed')
        best = {key: row[key] for key in WINNER}
        cursor = row['end']
    if state['next'] != cursor or state['best'] != best:
        raise ValueError('Checkpoint cursor or incumbent mismatch')
    verify_winner(state['best'], ctx)


def run_range(ctx, start, end, path, chunk_size=100000, max_chunks=None, deadline=None):
    if chunk_size < 1:
        raise ValueError('Chunk size must be positive')
    validate_ranges([(start, end)], ctx['orbit']['dense_ends'][-1])
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix(path.suffix+'.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError('Range checkpoint already has an exclusive writer') from error
        if sha256(ctx['input_path'].read_bytes()).hexdigest() != ctx['manifest']['input_sha256']:
            raise ValueError('Native input checksum changed')
        if path.exists():
            state = load_checkpoint(path)
            validate_state(state, ctx, start, end)
        else:
            state = dict(manifest=ctx['manifest'], start=start, end=end, next=start,
                         best=ctx['manifest']['seed'], chunks=[])
            atomic_json(path, state)
        completed = 0
        while state['next'] < end and (max_chunks is None or completed < max_chunks):
            begin = state['next']
            finish = min(end, begin+chunk_size)
            remaining = None if deadline is None else deadline-perf_counter()
            if remaining is not None and remaining <= 0:
                break
            try:
                row = native_chunk(ctx, begin, finish, state['best'], timeout=remaining)
            except subprocess.TimeoutExpired:
                break  # The last durable cursor still names the unfinished chunk.
            state['chunks'].append(row)
            state['next'] = finish
            state['best'] = {key: row[key] for key in WINNER}
            atomic_json(path, state)
            completed += 1
        return state


def merge(states, ranges, total):
    coverage = validate_ranges(ranges, total)
    ordered = sorted(states, key=lambda state: state['start'])
    if [(state['start'], state['end']) for state in ordered] != list(ranges):
        raise ValueError('Results do not exactly cover the declared range set')
    if any(state['next'] != state['end'] for state in ordered):
        raise ValueError('Cannot certify incomplete ranges')
    if any(state['manifest'] != ordered[0]['manifest'] for state in ordered):
        raise ValueError('Cannot merge different input manifests')
    chunks = [row for state in ordered for row in state['chunks']]
    result = {key: sum(row[key] for row in chunks) for key in COUNTERS}
    if result['visited'] != coverage:
        raise ValueError('Merged coverage mismatch')
    return dict(result, best=min((state['best'] for state in ordered), key=winner_order),
                scan_seconds=sum(row['scan_seconds'] for row in chunks),
                native_seconds=sum(row['native_seconds'] for row in chunks), chunks=len(chunks))



def production_plan(ctx):
    total = ctx['orbit']['dense_ends'][-1]
    ranges = [(i*total//6, (i+1)*total//6) for i in range(6)]
    validate_ranges(ranges, total)
    return dict(version=1, manifest_sha256=digest(ctx['manifest']), canonical_pairs=total,
                full_labelled_pairs=ctx['orbit']['full_ends'][-1], ranges=ranges,
                workers=6, chunk_size=100000, maximum_execution_seconds=BUDGET_SECONDS,
                scope='all canonical reversal representatives; ties use original ordinals')


def prepare_plan(ctx, directory):
    plan = production_plan(ctx)
    path = Path(directory)/'run-plan.json'
    if path.exists():
        # JSON represents interval tuples as lists.
        if digest(load_checkpoint(path)) != digest(plan):
            raise ValueError('Existing production plan differs from current inputs')
    else:
        atomic_json(path, plan)
    return plan


def execute_plan(ctx, plan, directory, seconds=BUDGET_SECONDS):
    if digest(plan) != digest(production_plan(ctx)):
        raise ValueError('Production plan does not match the certified inputs')
    if not 0 < seconds <= BUDGET_SECONDS:
        raise ValueError('Execution budget must be positive and at most eight hours')
    ranges = [tuple(pair) for pair in plan['ranges']]
    began = perf_counter()
    deadline = began+seconds
    def worker(item):
        i, (start, end) = item
        return run_range(ctx, start, end, Path(directory)/'ranges'/f'range-{i}.json',
                         chunk_size=plan['chunk_size'], deadline=deadline)
    with ThreadPoolExecutor(max_workers=plan['workers']) as pool:
        states = list(pool.map(worker, enumerate(ranges)))
    complete = all(state['next'] == state['end'] for state in states)
    result = dict(status='complete' if complete else 'budget_exhausted',
                  manifest_sha256=digest(ctx['manifest']), plan=plan,
                  covered_canonical_pairs=sum(state['next']-state['start'] for state in states),
                  canonical_pairs=ctx['orbit']['dense_ends'][-1],
                  next_ordinals=[state['next'] for state in states],
                  best=min((state['best'] for state in states), key=winner_order),
                  wall_seconds=perf_counter()-began, execution_budget_seconds=seconds)
    result['verified_best'] = verify_winner(result['best'], ctx)
    if complete:
        result['complete_result'] = merge(states, ranges, result['canonical_pairs'])
        result['represented_full_labels'] = 2*result['canonical_pairs']
    atomic_json(Path(directory)/'run-status.json', result)
    return result


def original_reference(ctx, ranges):
    reference = dict(ctx, binary=original.executable(), input_path=ctx['original_input'])
    totals = {key: 0 for key in COUNTERS}
    winners = []
    for start, end in ranges:
        seed = ctx['manifest']['seed']
        positions = [original_ordinal(dense, ctx['orbit']) for dense in range(start, end)]
        segments = []
        begin = previous = positions[0]
        for position in positions[1:]:
            if position != previous+1:
                segments.append((begin, previous+1))
                begin = position
            previous = position
        segments.append((begin, previous+1))
        for begin, finish in segments:
            row = original.native_chunk(reference, begin, finish, seed)
            for key in COUNTERS:
                totals[key] += row[key]
            seed = {key: row[key] for key in WINNER}
        winners.append(seed)
    return dict(totals, best=min(winners, key=winner_order))


def pilot(directory):
    directory = Path(directory)
    if any((directory/mode).exists() for mode in ('serial', 'parallel')):
        raise ValueError('Canonical timing requires fresh checkpoint directories')
    began = perf_counter()
    ctx = context(directory)
    total = ctx['orbit']['dense_ends'][-1]
    ranges = [(i*(total-1024)//5, i*(total-1024)//5+1024) for i in range(6)]
    validate_ranges(ranges, total)
    runs = {}
    for mode, workers in (('serial', 1), ('parallel', 6)):
        started = perf_counter()
        def worker(item):
            i, (start, end) = item
            return run_range(ctx, start, end, directory/mode/f'range-{i}.json', chunk_size=512)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            states = list(pool.map(worker, enumerate(ranges)))
        runs[mode] = dict(merge(states, ranges, total), wall_seconds=perf_counter()-started)
    reference = original_reference(ctx, ranges)
    for key in (*COUNTERS, 'best'):
        if runs['serial'][key] != runs['parallel'][key] or runs['serial'][key] != reference[key]:
            raise AssertionError('Canonical serial/parallel/original engine disagreement')
    # Plan creation is reviewable preparation, not a production launch.
    plan = prepare_plan(ctx, directory)
    return dict(scope='six fixed canonical ranges only; production not launched', ranges=ranges,
                manifest=ctx['manifest'], orbit_certificate=ctx['orbit']['certificate'],
                production_plan=plan, runs=runs, original_engine_reference=reference,
                verified_best=verify_winner(runs['parallel']['best'], ctx),
                input_bytes=ctx['input_path'].stat().st_size,
                checkpoint_bytes=sum(path.stat().st_size for path in directory.rglob('*.json')),
                measured_parallel_speedup=runs['serial']['wall_seconds']/runs['parallel']['wall_seconds'],
                canonical_pair_rate=6144/runs['parallel']['wall_seconds'],
                same_rate_full_seconds=total/6144*runs['parallel']['wall_seconds'],
                seconds=perf_counter()-began)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'pilot', 'run'))
    parser.add_argument('--directory', type=Path, required=True)
    parser.add_argument('--seed', type=Path)
    parser.add_argument('--seconds', type=float, default=BUDGET_SECONDS)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    if args.action == 'pilot':
        if args.seed is not None:
            parser.error('The frozen pilot uses the Stage 57 seed')
        result = pilot(args.directory)
    else:
        ctx = context(args.directory, args.seed)
        if args.action == 'prepare':
            result = dict(plan=prepare_plan(ctx, args.directory), orbit_certificate=ctx['orbit']['certificate'])
        else:
            plan = load_checkpoint(args.directory/'run-plan.json')
            result = execute_plan(ctx, plan, args.directory, args.seconds)
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
