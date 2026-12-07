"""Archive and verify a completed period-26 search without native input copies."""

import argparse
from contextlib import ExitStack
import fcntl
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from english_model import DATA
from fourgram_model import fourgram_table
from period26_bound import source_data
import period26_canonical as canonical
from period26_orbits import certify
from period26_ranges import digest, verify_winner, winner_order
import period26_tail as tail

SOURCE = Path(__file__)
TOTAL = 132665209
FULL_LABELS = 265330418
FILES = {
    'snapshot.json': 'evidence/snapshot.json',
    'old-run-plan.json': 'evidence/old-run-plan.json',
    'new-run-plan.json': 'run-plan.json',
    'run-status.json': 'run-status.json',
    **{f'prefixes/range-{i}.json': f'evidence/prefixes/range-{i}.json' for i in range(6)},
    **{f'tails/range-{i}.json': f'ranges/range-{i}.json' for i in range(6)},
}
NEW_SOURCES = ('period26_tail.py', 'period26_tail.cpp',
               'period26_unary_bound.py', 'period26_unary_bound.cpp')


def byte_hash(value):
    return sha256(value).hexdigest()


def envelope(content):
    record = json.loads(content)
    if record['sha256'] != digest(record['payload']):
        raise ValueError('Evidence envelope checksum mismatch')
    return record['payload']


def verify_sources(manifest):
    for name, expected in manifest['source_hashes'].items():
        if byte_hash(SOURCE.with_name(name).read_bytes()) != expected:
            raise ValueError('Pinned source changed: ' + name)
    for name, expected in manifest.get('data_hashes', {}).items():
        if byte_hash((DATA / name).read_bytes()) != expected:
            raise ValueError('Pinned data changed: ' + name)


def rebuild_context(old_manifest):
    """Reconstruct the canonical input in memory; no compiler or process is used."""
    verify_sources(old_manifest)
    ciphertext, cribs, alphabets, groups, _ = source_data()
    orbit = certify(alphabets, groups)
    if old_manifest['orbit_certificate'] != orbit['certificate']:
        raise ValueError('Reversal certificate changed')
    if old_manifest['version'] != 61 or old_manifest['total_pairs'] != TOTAL:
        raise ValueError('Unexpected predecessor scope')
    if old_manifest['full_pairs'] != FULL_LABELS:
        raise ValueError('Unexpected original label count')
    catalogue_hash = byte_hash(('\n'.join(alphabets) + '\n').encode('ascii'))
    if catalogue_hash != old_manifest['catalogue_sha256']:
        raise ValueError('Alphabet catalogue changed')
    known = {position - 1 for position, _ in cribs}
    starts = [i for i in range(94) if any(j not in known for j in range(i, i + 4))]
    lines = [' '.join(map(str, fourgram_table())), str(len(starts)),
             ' '.join(map(str, starts)), ciphertext, str(len(cribs))]
    lines += [f'{position - 1} {letter}' for position, letter in cribs]
    lines += [str(len(alphabets)), *alphabets, str(len(orbit['canonical']))]
    for row in orbit['canonical']:
        lines += [f"{len(row['plain'])} {len(row['cipher'])} {row['original_start']}",
                  ' '.join(map(str, row['plain'])), ' '.join(map(str, row['plain_slots'])),
                  ' '.join(map(str, row['cipher']))]
    content = ('\n'.join(lines) + '\n').encode('ascii')
    if byte_hash(content) != old_manifest['input_sha256']:
        raise ValueError('Regenerated native input differs')
    ctx = dict(ciphertext=ciphertext, cribs=cribs, alphabets=alphabets,
               groups=groups, ends=orbit['full_ends'], orbit=orbit, manifest=old_manifest)
    verify_winner(old_manifest['seed'], ctx)
    return ctx, dict(sha256=byte_hash(content), bytes=len(content))


def verify_evidence(contents):
    """Validate preserved prefixes and tails using the pinned search validators."""
    if set(contents) != set(FILES):
        raise ValueError('Expected the exact sixteen-file closure evidence set')
    status = envelope(contents['run-status.json'])
    if not status.get('scope_complete') or not status.get('complete_full_census'):
        raise ValueError('The run does not report terminal full coverage')
    snapshot = envelope(contents['snapshot.json'])
    if snapshot['kind'] != 'production':
        raise ValueError('A pilot cannot certify the full census')
    expected_names = {'old-run-plan.json', 'canonical-input.txt',
                      *(f'prefixes/range-{i}.json' for i in range(6))}
    if set(snapshot['file_sha256']) != expected_names:
        raise ValueError('Unexpected predecessor evidence set')
    for name, expected in snapshot['file_sha256'].items():
        if name != 'canonical-input.txt' and byte_hash(contents[name]) != expected:
            raise ValueError('Preserved predecessor bytes changed: ' + name)
    ctx, input_record = rebuild_context(snapshot['old_manifest'])
    if input_record['sha256'] != snapshot['file_sha256']['canonical-input.txt']:
        raise ValueError('Omitted input does not match preserved evidence')
    old_plan = envelope(contents['old-run-plan.json'])
    if digest(old_plan) != digest(canonical.production_plan(ctx)):
        raise ValueError('Old production plan changed')
    ranges = [tuple(pair) for pair in old_plan['ranges']]
    if ranges != [tuple(pair) for pair in snapshot['ranges']] or snapshot['scope_size'] != TOTAL:
        raise ValueError('Snapshot coverage differs from its old plan')
    prefixes = [envelope(contents[f'prefixes/range-{i}.json']) for i in range(6)]
    for state, (start, end) in zip(prefixes, ranges):
        canonical.validate_state(state, ctx, start, end)
    if [state['next'] for state in prefixes] != snapshot['next_ordinals']:
        raise ValueError('Preserved split points changed')
    seed = min((state['best'] for state in prefixes), key=winner_order)
    seed = canonical.canonical_seed(seed, ctx, ctx['orbit'])
    manifest = dict(version=66, old_manifest=ctx['manifest'], snapshot=snapshot,
                    snapshot_file_sha256=byte_hash(contents['snapshot.json']),
                    input_sha256=input_record['sha256'], seed=seed, total_pairs=TOTAL,
                    source_hashes={name: byte_hash(SOURCE.with_name(name).read_bytes())
                                   for name in NEW_SOURCES})
    ctx.update(manifest=manifest, prefixes=prefixes, evidence=snapshot)
    plan = envelope(contents['new-run-plan.json'])
    if digest(plan) != digest(tail.tail_plan(ctx)):
        raise ValueError('New tail plan or source manifest changed')
    states = [envelope(contents[f'tails/range-{i}.json']) for i in range(6)]
    result = tail.summarize(ctx, states)
    if not result['complete_full_census'] or result['covered_canonical_pairs'] != TOTAL:
        raise ValueError('The preserved prefix/tail union is incomplete')
    for name, value in result.items():
        if status.get(name) != value:
            raise ValueError('Terminal status differs from checkpoint evidence: ' + name)
    old_chunks = [row for state in prefixes for row in state['chunks']]
    new_chunks = [row for state in states for row in state['chunks']]
    return dict(complete=True, canonical_pairs=TOTAL, full_labelled_pairs=FULL_LABELS,
                implicit_complete_key_labels=FULL_LABELS * 26**3,
                old_chunks=len(old_chunks), new_chunks=len(new_chunks),
                old_prefix_counters=result['old_prefix_counters'],
                new_tail_counters=result['new_tail_counters'], winner=result['verified_best'],
                source_manifest_sha256=digest(manifest), regenerated_input=input_record,
                old_native_elapsed_sum_seconds=sum(row['native_seconds'] for row in old_chunks),
                new_native_elapsed_sum_seconds=sum(row['native_seconds'] for row in new_chunks),
                new_run_wall_seconds=status['wall_seconds'])


def verify_bundle(directory):
    directory = Path(directory)
    index = json.loads((directory / 'manifest.json').read_text())
    if index['format_version'] != 1 or set(index['files']) != set(FILES):
        raise ValueError('Unsupported closure bundle format')
    contents = {}
    for name, expected in index['files'].items():
        content = (directory / name).read_bytes()
        if len(content) != expected['bytes'] or byte_hash(content) != expected['sha256']:
            raise ValueError('Archived file changed: ' + name)
        contents[name] = content
    result = verify_evidence(contents)
    if result != index['result']:
        raise ValueError('Archived summary differs from verified evidence')
    if index['omitted_native_input'] != result['regenerated_input']:
        raise ValueError('Omitted native input metadata differs')
    if index['extractor_source_sha256'] != byte_hash(SOURCE.read_bytes()):
        raise ValueError('Closure extractor source changed')
    return result


def extract(run_directory, output_directory):
    """Archive a terminal run under all six tail locks; never stop a worker."""
    run_directory, output_directory = Path(run_directory), Path(output_directory)
    if output_directory.exists():
        raise ValueError('A fresh archive destination is required')
    status_path = run_directory / 'run-status.json'
    if not status_path.exists():
        raise ValueError('Run has no terminal status; keep waiting')
    status = envelope(status_path.read_bytes())
    if not status.get('complete_full_census'):
        raise ValueError('Cannot archive an incomplete run as a closure')
    with ExitStack() as stack:
        for i in range(6):
            # Existing read-only descriptors suffice for advisory exclusive locks.
            handle = stack.enter_context((run_directory / 'ranges' / f'range-{i}.json.lock').open('rb'))
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as error:
                raise RuntimeError('A tail writer is still active') from error
        contents = {name: (run_directory / source).read_bytes() for name, source in FILES.items()}
        result = verify_evidence(contents)
        index = dict(format_version=1,
                     scope='Exact frozen fourgram maximum over the complete Stage 54 period-26 family',
                     files={name: dict(sha256=byte_hash(content), bytes=len(content))
                            for name, content in contents.items()},
                     omitted_native_input=result['regenerated_input'],
                     extractor_source_sha256=byte_hash(SOURCE.read_bytes()), result=result)
        output_directory.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(prefix='.period26-closure-', dir=output_directory.parent) as temporary:
            temporary = Path(temporary)
            for name, content in contents.items():
                tail.write_bytes_new(temporary / name, content)
            tail.write_bytes_new(temporary / 'manifest.json',
                                 (json.dumps(index, indent=2) + '\n').encode('utf8'))
            verify_bundle(temporary)
            temporary.rename(output_directory)
            parent = os.open(output_directory.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(parent)
            finally:
                os.close(parent)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('extract', 'verify'))
    parser.add_argument('--directory', type=Path, required=True, help='portable archive directory')
    parser.add_argument('--run-directory', type=Path)
    args = parser.parse_args()
    if args.action == 'extract':
        if args.run_directory is None:
            parser.error('extract requires --run-directory')
        result = extract(args.run_directory, args.directory)
    else:
        result = verify_bundle(args.directory)
    print(json.dumps(result, indent=2))
