"""Search all feasible two-counter schedules and observed alphabet placements."""

import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sys
import subprocess
from tempfile import NamedTemporaryFile, gettempdir
import time

from component_connectivity import alphabets_for, legal_placements, ranked_components
from english_model import DATA
from independent_wheels import components_for
from lexical_model import trained_model
from fourgram_model import score as fourgram_score
from two_carry_controls import encode
from native_wheel_search import run_jobs
from periods import DEFAULT_INPUT, read_cribs
from two_carry_search import representative
from two_carry_wheels import model, scan


ROOT = Path(__file__).resolve().parents[1]
SEED_BASE = 25013000
BATCH_SIZE = 512


def provenance():
    paths = ['data/k4.json', 'data/english-fourgrams.txt', 'data/english-words.json']
    paths += ['experiments/' + name for name in (
        'native_k4_search.py', 'native_wheel_search.py', 'wheel_anneal.cpp',
        'component_connectivity.py', 'two_carry_wheels.py', 'two_carry_search.py',
        'independent_wheels.py', 'fourgram_model.py', 'lexical_model.py')]
    return {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in paths}


def selected_jobs(ciphertext, cribs, settings):
    graph = components_for(ciphertext, cribs)
    ordinal = 0
    for schedule_index, setting in enumerate(settings):
        components, _ = model(graph, *setting[:2])
        ranked = ranked_components(components, setting[2:])
        states = sorted(legal_placements(ranked))
        for placement_index, state in enumerate(states):
            yield {'ciphertext': ciphertext, 'cribs': cribs, 'setting': setting,
                   'alphabets': alphabets_for(ranked, state), 'seed': SEED_BASE + ordinal}, {
                       'ordinal': ordinal, 'schedule_index': schedule_index,
                       'placement_index': placement_index, 'placement': state}
            ordinal += 1


def retain(best, row, field, limit=20):
    reading = row['reading']
    if reading in best or (len(best) == limit and row[field] <= min(r[field] for r in best.values())):
        return
    best[reading] = row
    if len(best) > limit:
        del best[min(best, key=lambda text: best[text][field])]


def atomic_write(path, content):
    """Publish a complete checkpoint through a unique temporary file."""
    temporary = None
    try:
        with NamedTemporaryFile(prefix='.checkpoint-', suffix='.tmp', dir=path.parent, delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


@contextmanager
def checkpoint_guard(directory, configuration):
    """Permit one writer and keep its fingerprint configuration immutable."""
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / '.lock').open('a+b') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError('Another search owns this checkpoint directory') from error
        try:
            config_file = directory / 'configuration.json'
            if config_file.exists():
                if config_file.read_bytes() != configuration:
                    raise ValueError('Checkpoint configuration differs from this run')
            else:
                if any(directory.glob('batch-*.json')):
                    raise ValueError('Checkpoint batches have no configuration provenance')
                atomic_write(config_file, configuration)
            yield
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def verify_checkpoint_results(jobs, results):
    """Verify the restored procedure, alphabets, rank placement and reading."""
    if len(results) != len(jobs):
        raise ValueError('Checkpoint batch does not match job count')
    alphabet_letters = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
    for row, job in zip(results, jobs):
        setting = row.get('setting')
        if (row.get('seed') != job['seed'] or not isinstance(setting, (list, tuple))
                or tuple(setting) != tuple(job['setting'])):
            raise ValueError('Checkpoint result does not match its job')
        alphabets, reading = row.get('alphabets'), row.get('reading')
        if (not isinstance(alphabets, (list, tuple)) or len(alphabets) != 2
                or any(not isinstance(a, str) or sorted(a) != alphabet_letters for a in alphabets)):
            raise ValueError('Checkpoint alphabets are not permutations')
        if (not isinstance(reading, str) or len(reading) != len(job['ciphertext'])
                or any(c not in alphabet_letters for c in reading)):
            raise ValueError('Checkpoint reading has invalid letters or length')
        observed = ({p for _, p in job['cribs']}, {job['ciphertext'][i-1] for i, _ in job['cribs']})
        for before, after, letters in zip(job['alphabets'], alphabets, observed):
            if any(before.index(letter) != after.index(letter) for letter in letters):
                raise ValueError('Checkpoint result moved an observed alphabet rank')
        known = {i-1 for i, _ in job['cribs']}
        if (fourgram_score(reading, known) != row.get('score')
                or encode(reading, alphabets, job['setting']) != job['ciphertext']
                or any(reading[i-1] != p for i, p in job['cribs'])):
            raise ValueError('Checkpoint result failed independent verification')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--restarts', type=int, default=3)
    parser.add_argument('--proposals', type=int, default=3000)
    parser.add_argument('--checkpoint', type=Path, help='override the fingerprinted temporary checkpoint directory')
    args = parser.parse_args()
    if args.restarts < 1 or args.proposals < 0:
        parser.error('expected positive restarts and nonnegative proposals')
    source_hashes = provenance()
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    _, labelled = scan(ciphertext, cribs)
    settings = sorted({representative(setting) for setting in labelled})
    configuration = {'source_hashes': source_hashes, 'seed_base': SEED_BASE,
                     'compiler': subprocess.run(['g++', '--version'], text=True, capture_output=True, check=True).stdout.splitlines()[0],
                     'restarts': args.restarts, 'proposals_per_restart': args.proposals,
                     'batch_size': BATCH_SIZE, 'score_order': 4, 'settings': settings}
    encoded = json.dumps(configuration, sort_keys=True, separators=(',', ':')).encode()
    fingerprint = hashlib.sha256(encoded).hexdigest()
    checkpoint = args.checkpoint or Path(gettempdir()) / ('k4-native-all-' + fingerprint[:20])
    with checkpoint_guard(checkpoint, encoded):
        lexical = trained_model()
        digest = hashlib.sha256()
        seen = set()
        best_character, best_lexical = {}, {}
        placement_counts = [0] * len(settings)
        batch, metadata = [], []
        total = 0
        batch_index = 0
        elapsed_before = time.perf_counter()
        native_seconds = lexical_seconds = 0.0

        def consume(jobs, labels):
            nonlocal batch_index, total, native_seconds, lexical_seconds
            target = checkpoint / f'batch-{batch_index:05d}.json'
            resumed = target.exists()
            if resumed:
                record = json.loads(target.read_text())
                results = record['results']
                verify_checkpoint_results(jobs, results)
            else:
                start = time.perf_counter()
                results = run_jobs(jobs, restarts=args.restarts, proposals=args.proposals)
                record = {'native_seconds': time.perf_counter() - start, 'results': results}
                atomic_write(target, (json.dumps(record, separators=(',', ':')) + '\n').encode())
            native_seconds += record['native_seconds']
            for result, label in zip(results, labels):
                row = dict(result, **label)
                digest.update((json.dumps(row, sort_keys=True, separators=(',', ':')) + '\n').encode())
                placement_counts[label['schedule_index']] += 1
                total += 1
                if row['reading'] not in seen:
                    seen.add(row['reading'])
                    start = time.perf_counter()
                    row['lexical_score'] = lexical.score(row['reading'])
                    lexical_seconds += time.perf_counter() - start
                    retain(best_character, row, 'score')
                    retain(best_lexical, row, 'lexical_score')
            batch_index += 1
            print(json.dumps({'batch': batch_index, 'completed': total, 'resumed': resumed,
                              'elapsed_seconds': round(time.perf_counter() - elapsed_before, 2),
                              'best_fourgram': max(r['score'] for r in best_character.values())}),
                  file=sys.stderr, flush=True)

        for job, label in selected_jobs(ciphertext, cribs, settings):
            batch.append(job)
            metadata.append(label)
            if len(batch) == BATCH_SIZE:
                consume(batch, metadata)
                batch, metadata = [], []
        if batch:
            consume(batch, metadata)
        if provenance() != source_hashes:
            raise RuntimeError('A source or model fixture changed during the search')
        print(json.dumps(dict(configuration, fingerprint=fingerprint, labelled_schedules=len(labelled),
                              unit_representatives=len(settings), placements=total, placement_counts=placement_counts,
                              total_proposals=total * args.restarts * args.proposals, unique_readings=len(seen),
                              results_sha256=digest.hexdigest(), native_seconds=native_seconds,
                              lexical_seconds=lexical_seconds,
                              elapsed_seconds=time.perf_counter() - elapsed_before,
                              top_fourgram=sorted(best_character.values(), key=lambda r: r['score'], reverse=True),
                              top_lexical=sorted(best_lexical.values(), key=lambda r: r['lexical_score'], reverse=True)), indent=2))


if __name__ == '__main__':
    main()
