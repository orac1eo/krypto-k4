"""Search all feasible two-counter schedules and observed alphabet placements."""

import argparse
import hashlib
import json
from pathlib import Path
import sys
import subprocess
from tempfile import gettempdir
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
    checkpoint.mkdir(parents=True, exist_ok=True)
    config_file = checkpoint / 'configuration.json'
    if config_file.exists() and config_file.read_bytes() != encoded:
        raise ValueError('Checkpoint configuration differs from this run')
    config_file.write_bytes(encoded)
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
            if len(results) != len(jobs) or any(row['seed'] != job['seed'] for row, job in zip(results, jobs)):
                raise ValueError('Checkpoint batch does not match job order')
            for row, job in zip(results, jobs):
                known = {i-1 for i, _ in job['cribs']}
                if (fourgram_score(row['reading'], known) != row['score']
                        or encode(row['reading'], row['alphabets'], job['setting']) != job['ciphertext']
                        or any(row['reading'][i-1] != p for i, p in job['cribs'])):
                    raise ValueError('Checkpoint result failed independent verification')
        else:
            start = time.perf_counter()
            results = run_jobs(jobs, restarts=args.restarts, proposals=args.proposals)
            record = {'native_seconds': time.perf_counter() - start, 'results': results}
            temporary = target.with_suffix('.tmp')
            temporary.write_text(json.dumps(record, separators=(',', ':')) + '\n')
            temporary.replace(target)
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
