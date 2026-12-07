"""Checkpointed, bounded range pilot for the period-26 alphabet family."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import fcntl
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory, gettempdir
from time import perf_counter

from english_model import DATA
from fourgram_model import fourgram_table
from period26_bound import CENSUS, source_data, verify_record
from period26_shared_bound import locate, sample_ordinals
from periods import DEFAULT_INPUT

SOURCE = Path(__file__).with_suffix('.cpp')
COUNTERS = ('visited', 'old_pruned', 'shared_pruned', 'completed', 'shared_lookups', 'exact_lookups')
WINNER = ('ordinal', 'plaintext_id', 'ciphertext_id', 'assignment_index', 'score')


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def executable():
    target = Path(gettempdir()) / ('k4-period26-ranges-' + sha256(SOURCE.read_bytes()).hexdigest()[:20])
    if not target.exists():
        with TemporaryDirectory(prefix='k4-period26-ranges-') as directory:
            temporary = Path(directory)/'engine'
            subprocess.run(['g++', '-O3', '-std=c++17', str(SOURCE), '-o', str(temporary)], check=True)
            temporary.replace(target)
    return target


def atomic_json(path, payload):
    """Replace a checkpoint only after its file and parent directory are durable."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name+f'.{os.getpid()}.tmp')
    with temporary.open('w') as handle:
        json.dump(dict(payload=payload, sha256=digest(payload)), handle, sort_keys=True, indent=2)
        handle.write('\n')
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)
    directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def load_checkpoint(path):
    envelope = json.loads(Path(path).read_text())
    payload = envelope['payload']
    if envelope['sha256'] != digest(payload):
        raise ValueError('Checkpoint checksum mismatch')
    return payload


def validate_ranges(ranges, total):
    if not ranges or list(ranges) != sorted(ranges):
        raise ValueError('Ranges must be nonempty and sorted')
    previous = 0
    for start, end in ranges:
        if not 0 <= start < end <= total or start < previous:
            raise ValueError('Invalid or overlapping ranges')
        previous = end
    return sum(end-start for start, end in ranges)


def winner_order(row):
    return -row['score'], row['ordinal'], row['assignment_index']


def context(directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    ciphertext, cribs, alphabets, groups, _ = source_data()
    _, ends = sample_ordinals(groups)
    prior = json.loads((DATA/'period26-bound-pilot.json').read_text())
    seed = verify_record(dict(prior, ordinal=prior['best_pair']), ciphertext, cribs, alphabets)
    seed = {key: seed[key] for key in WINNER}
    known = {position-1 for position, _ in cribs}
    starts = [i for i in range(94) if any(j not in known for j in range(i, i+4))]
    lines = [' '.join(map(str, fourgram_table())), str(len(starts)), ' '.join(map(str, starts)), ciphertext, str(len(cribs))]
    lines += [f'{position-1} {letter}' for position, letter in cribs]
    lines += [str(len(alphabets)), *alphabets, str(len(groups))]
    for left, right in groups:
        lines += [f'{len(left)} {len(right)}', ' '.join(map(str, left)), ' '.join(map(str, right))]
    content = ('\n'.join(lines)+'\n').encode('ascii')
    input_hash = sha256(content).hexdigest()
    input_path = directory/('input-'+input_hash+'.txt')
    if input_path.exists():
        if sha256(input_path.read_bytes()).hexdigest() != input_hash:
            raise ValueError('Existing input file is corrupt')
    else:
        with input_path.open('xb') as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
    source_names = ('period26_ranges.py', 'period26_ranges.cpp', 'period26_bound.py', 'period26_shared_bound.py',
                    'period24_keyword_completion.py', 'english_model.py', 'fourgram_model.py', 'keyword_wheels.py',
                    'periodic_keyword_alphabets.py', 'periods.py')
    manifest = dict(version=1, input_sha256=input_hash, total_pairs=ends[-1], seed=seed,
                    source_hashes={name: sha256(Path(__file__).with_name(name).read_bytes()).hexdigest() for name in source_names},
                    catalogue_sha256=sha256(('\n'.join(alphabets)+'\n').encode('ascii')).hexdigest(),
                    data_hashes={str(path.relative_to(DATA)): sha256(path.read_bytes()).hexdigest()
                                 for path in (CENSUS, DEFAULT_INPUT, DATA/'english-words.json', DATA/'english-fourgrams.txt',
                                              DATA/'period26-bound-pilot.json')})
    result = dict(input_path=input_path, manifest=manifest, ciphertext=ciphertext, cribs=cribs,
                  alphabets=alphabets, groups=groups, ends=ends, binary=executable())
    verify_winner(seed, result)
    return result


def verify_winner(row, ctx):
    _, left, right = locate(row['ordinal'], ctx['groups'], ctx['ends'])
    if (left, right) != (row['plaintext_id'], row['ciphertext_id']):
        raise ValueError('Winner ordinal and alphabet IDs disagree')
    return verify_record(row, ctx['ciphertext'], ctx['cribs'], ctx['alphabets'])


def native_chunk(ctx, start, end, seed):
    command = [str(ctx['binary']), str(ctx['input_path']), str(start), str(end)]
    command += [str(seed[key]) for key in ('score', 'ordinal', 'plaintext_id', 'ciphertext_id', 'assignment_index')]
    process = subprocess.run(command, capture_output=True, text=True, check=True)
    row = json.loads(process.stdout)
    validate_chunk(row, start, end)
    verify_winner(row, ctx)
    if winner_order(row) > winner_order(seed):
        raise ValueError('Native output loses the supplied incumbent')
    if row['ordinal'] != seed['ordinal'] and not start <= row['ordinal'] < end:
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
        if row['ordinal'] != best['ordinal'] and not start <= row['ordinal'] < row['end']:
            raise ValueError('Checkpoint winner is outside covered scope')
        if winner_order(row) > winner_order(best):
            raise ValueError('Checkpoint incumbent regressed')
        best = {key: row[key] for key in WINNER}
        cursor = row['end']
    if state['next'] != cursor or state['best'] != best:
        raise ValueError('Checkpoint cursor or incumbent mismatch')
    verify_winner(state['best'], ctx)


def run_range(ctx, start, end, path, chunk_size=512, max_chunks=None):
    if chunk_size < 1:
        raise ValueError('Chunk size must be positive')
    validate_ranges([(start, end)], ctx['ends'][-1])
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
            row = native_chunk(ctx, begin, finish, state['best'])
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


def pilot(directory):
    directory = Path(directory)
    if any((directory/mode).exists() for mode in ('serial', 'parallel')):
        raise ValueError('Timing requires fresh serial and parallel checkpoint directories; use run_range for resume')
    began = perf_counter()
    ctx = context(directory)
    total = ctx['ends'][-1]
    ranges = [(i*(total-1024)//5, i*(total-1024)//5+1024) for i in range(6)]
    validate_ranges(ranges, total)
    runs = {}
    for mode, workers in (('serial', 1), ('parallel', 6)):
        started = perf_counter()
        def worker(item):
            i, (start, end) = item
            return run_range(ctx, start, end, Path(directory)/mode/f'range-{i}.json')
        with ThreadPoolExecutor(max_workers=workers) as pool:
            states = list(pool.map(worker, enumerate(ranges)))
        runs[mode] = dict(merge(states, ranges, total), wall_seconds=perf_counter()-started)
    for key in (*COUNTERS, 'best', 'chunks'):
        if runs['serial'][key] != runs['parallel'][key]:
            raise AssertionError('Serial and parallel results disagree')
    completed = [load_checkpoint(Path(directory)/'parallel'/f'range-{i}.json') for i in range(6)]
    # A completed resume validates every saved winner without launching native work.
    resumed = [run_range(ctx, start, end, Path(directory)/'parallel'/f'range-{i}.json')
               for i, (start, end) in enumerate(ranges)]
    if completed != resumed:
        raise AssertionError('Completed resume changed state')
    files = list(Path(directory).rglob('*'))
    checkpoint_bytes = sum(path.stat().st_size for path in files if path.suffix == '.json')
    return dict(scope='six fixed disjoint 1024-label ranges; no full-family scan', ranges=ranges,
                manifest=ctx['manifest'], runs=runs, verified_best=verify_winner(runs['parallel']['best'], ctx),
                input_bytes=ctx['input_path'].stat().st_size, checkpoint_bytes=checkpoint_bytes,
                executable_bytes=ctx['binary'].stat().st_size,
                measured_parallel_speedup=runs['serial']['wall_seconds']/runs['parallel']['wall_seconds'],
                parallel_pair_rate=6144/runs['parallel']['wall_seconds'],
                same_rate_full_seconds=total/6144*runs['parallel']['wall_seconds'],
                seconds=perf_counter()-began)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--checkpoint-directory', type=Path, required=True)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = pilot(args.checkpoint_directory)
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
