"""Recover planted texts with both keyword alphabets withheld."""

import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
from time import perf_counter
from zipfile import ZipFile

from english_model import ARCHIVE_SHA256, DATA, HELD_OUT, TRAIN, archive_letters
from fourgram_model import score
from keyword_wheels import catalogue
from period24_keyword_completion import run_jobs
from periodic_keyword_alphabets import join_groups, recover

PLAN = DATA / 'keyword-alphabet-discovery-plan.json'
WINDOWS = DATA / 'keyword-alphabet-discovery-windows.json'
PRIOR = ('english-windows.json', 'english-validation-windows.json', 'english-discovery-windows.json')
POSITIONS = list(range(22, 35)) + list(range(64, 75))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def make_plan():
    census = json.loads((DATA / 'periodic-keyword-alphabets.json').read_text())
    if digest(DATA / 'english-words.json') != census['vocabulary_sha256']:
        raise ValueError('Vocabulary differs from Stage 54')
    entries = catalogue(json.loads((DATA / 'english-words.json').read_text())['counts'])
    alphabets = list(entries)
    if sha256(('\n'.join(alphabets) + '\n').encode('ascii')).hexdigest() != census['catalogue_sha256']:
        raise ValueError('Catalogue differs from Stage 54')
    ids = {a: i for i, a in enumerate(alphabets)}
    if any(a[::-1] not in ids for a in alphabets):
        raise ValueError('Catalogue is not closed under reversal')
    orbits = sorted(a for a in alphabets if a < a[::-1])
    chosen = Random(63001).sample(orbits, 64)
    labels = []
    for a in chosen:
        for global_id in sorted((ids[a], ids[a[::-1]])):
            alphabet = alphabets[global_id]
            labels.append(dict(local_id=len(labels), global_id=global_id,
                               alphabet=alphabet, recipe=entries[alphabet]))
    return dict(stage=63, period=26, clue_positions=POSITIONS,
                catalogue_seed=63001, catalogue_selection='sample 64 lexicographically sorted reversal representatives; each pair ordered by global ID',
                nested_sizes=[16, 64, 128], labels=labels,
                catalogue_sha256=census['catalogue_sha256'],
                vocabulary_sha256=census['vocabulary_sha256'],
                model_counts_sha256=digest(DATA / 'english-fourgrams.txt'),
                archive_sha256=ARCHIVE_SHA256, authors=list(HELD_OUT),
                training_authors=list(TRAIN), numerators=[3, 5], denominator=32,
                text_length=97, plant_seeds=list(range(63013, 63019)),
                plant_alphabet_distribution='two independent uniform labels from the first 16; equal labels allowed',
                key_distribution='26 independent uniform residues modulo 26',
                prior_sha256={name: digest(DATA / name) for name in PRIOR},
                selection_policy='retain every selected passage and outcome; no score-dependent replacement',
                objective='unchanged fourgram score excluding windows wholly inside clue positions',
                completion_policy='exact completion of every compatible pair in the 128-label Cartesian product; no truth-derived incumbent')


def prior_intervals():
    intervals = []
    for name, text in json.loads((DATA / PRIOR[0]).read_text()).items():
        work, start = name.split('@')
        intervals.append((work, int(start), len(text)))
    for name in PRIOR[1:]:
        intervals.extend((r['work'], r['start'], len(r['text']))
                         for r in json.loads((DATA / name).read_text())['samples'])
    return intervals


def build_windows(archive_path, plan):
    if digest(archive_path) != plan['archive_sha256']:
        raise ValueError('Unexpected archive hash')
    if set(plan['authors']) & set(plan['training_authors']):
        raise ValueError('Control and training authors overlap')
    intervals, samples = prior_intervals(), []
    with ZipFile(archive_path) as archive:
        for work in plan['authors']:
            letters = archive_letters(archive, work)
            for numerator in plan['numerators']:
                start = (len(letters) - 97) * numerator // plan['denominator']
                if any(w == work and max(start, other) < min(start + 97, other + length)
                       for w, other, length in intervals):
                    raise ValueError('Selected control overlaps a prior or new passage')
                intervals.append((work, start, 97))
                samples.append(dict(work=work, start=start, normalized_length=len(letters),
                                    numerator=numerator, sample=f'{work}@{start}',
                                    text=letters[start:start + 97].decode('ascii')))
    return dict(plan_sha256=digest(PLAN), archive_sha256=plan['archive_sha256'],
                normalization='omit first line; uppercase and retain ASCII A-Z', samples=samples)


def plant(sample, seed, labels):
    rng = Random(seed)
    plain_id, cipher_id = rng.randrange(16), rng.randrange(16)
    key = [rng.randrange(26) for _ in range(26)]
    plain, cipher = labels[plain_id]['alphabet'], labels[cipher_id]['alphabet']
    truth = sample['text']
    ciphertext = ''.join(cipher[(plain.index(x) + key[i % 26]) % 26]
                         for i, x in enumerate(truth))
    public = dict(ciphertext=ciphertext, cribs=[(i, truth[i - 1]) for i in POSITIONS])
    secret = dict(plain_id=plain_id, cipher_id=cipher_id, key=key, truth=truth)
    return public, secret


def solve_observations(ciphertext, cribs, alphabets):
    """No plaintext, true alphabet IDs, true key or score seed enters this function."""
    began = perf_counter()
    census, groups = join_groups(ciphertext, cribs, alphabets, 26)
    if census['free_slots'] != [8, 9, 10]:
        raise ValueError('Unexpected free phases')
    pairs = sorted((a, b) for left, right in groups for a, b in product(left, right))
    if len(pairs) != len(set(pairs)):
        raise AssertionError('Duplicate parent pair')
    records, native_seconds = [], 0.0
    # Bound batch memory even when the repeated-phase observation is vacuous.
    for first in range(0, len(pairs), 512):
        batch = pairs[first:first + 512]
        jobs = [dict(ciphertext=ciphertext, cribs=cribs, plain_alphabet=alphabets[a],
                     cipher_alphabet=alphabets[b],
                     key_mask=recover(ciphertext, cribs, alphabets[a], alphabets[b], 26)['key_mask'])
                for a, b in batch]
        optima, elapsed = run_jobs(jobs)
        native_seconds += elapsed
        records.extend(dict(plain_id=a, cipher_id=b, **optimum)
                       for (a, b), optimum in zip(batch, optima))
    return dict(records=records, parent_count=len(pairs), native_seconds=native_seconds,
                seconds=perf_counter() - began)


def evaluate(sample, seed, public, secret, solved, plan):
    truth = secret['truth']
    known = {i - 1 for i in plan['clue_positions']}
    truth_score = score(truth, known)
    true_parent = next(r for r in solved['records']
                       if (r['plain_id'], r['cipher_id']) == (secret['plain_id'], secret['cipher_id']))
    nested = []
    for size in plan['nested_sizes']:
        parents = [r for r in solved['records'] if r['plain_id'] < size and r['cipher_id'] < size]
        winner = min(parents, key=lambda r: (-r['score'], r['plain_id'], r['cipher_id'], r['assignment_index']))
        alternatives = [r for r in parents if r['reading'] != truth]
        next_wrong = min(alternatives, key=lambda r: (-r['score'], r['plain_id'], r['cipher_id'], r['assignment_index'])) if alternatives else None
        tied = [r for r in parents if r['score'] == winner['score']]
        nested.append(dict(catalogue_size=size, cartesian_labels=size * size,
                           compatible_parents=len(parents), implicit_completions=len(parents) * 26 ** 3,
                           winner=winner, exact_recovery=winner['reading'] == truth,
                           hidden_letters_correct=sum(x == y for i, (x, y) in enumerate(zip(winner['reading'], truth)) if i not in known),
                           truth_score_gap=winner['score'] - truth_score,
                           tied_winning_labels=len(tied), distinct_tied_winning_readings=len({r['reading'] for r in tied}),
                           parent_optima_above_truth=sum(r['score'] > truth_score for r in parents),
                           best_wrong_parent_optimum=next_wrong))
    return dict(sample=sample['sample'], seed=seed, public=public, planted=secret,
                truth_score=truth_score, true_parent_optimum=true_parent,
                true_parent_exact_recovery=true_parent['reading'] == truth,
                nested=nested, **solved)


def run():
    began = perf_counter()
    plan, windows = json.loads(PLAN.read_text()), json.loads(WINDOWS.read_text())
    if windows['plan_sha256'] != digest(PLAN):
        raise ValueError('Plan changed after window selection')
    for name, expected in plan['prior_sha256'].items():
        if digest(DATA / name) != expected:
            raise ValueError('Prior fixture changed')
    for name, key in (('english-fourgrams.txt', 'model_counts_sha256'), ('english-words.json', 'vocabulary_sha256')):
        if digest(DATA / name) != plan[key]:
            raise ValueError('Frozen model input changed')
    if len(windows['samples']) != len(plan['plant_seeds']) or len(windows['samples']) != 6:
        raise ValueError('Expected exactly six frozen controls')
    alphabets = [r['alphabet'] for r in plan['labels']]
    results = []
    for sample, seed in zip(windows['samples'], plan['plant_seeds']):
        public, secret = plant(sample, seed, plan['labels'])
        solved = solve_observations(public['ciphertext'], public['cribs'], alphabets)
        evaluated = evaluate(sample, seed, public, secret, solved, plan)
        results.append(evaluated)
        print(json.dumps(dict(sample=sample['sample'], parents=solved['parent_count'],
                              native_seconds=solved['native_seconds'],
                              recovered=[r['exact_recovery'] for r in evaluated['nested']])), flush=True)
    return dict(plan_sha256=digest(PLAN), windows_sha256=digest(WINDOWS),
                generator_sha256=digest(Path(__file__)),
                exact_engine_sha256=digest(Path(__file__).with_name('period24_complete.cpp')),
                controls=results, exact_recoveries={str(size): sum(r['nested'][i]['exact_recovery'] for r in results)
                                                   for i, size in enumerate(plan['nested_sizes'])},
                parent_count=sum(r['parent_count'] for r in results),
                implicit_completions=sum(r['parent_count'] for r in results) * 26 ** 3,
                native_seconds=sum(r['native_seconds'] for r in results), seconds=perf_counter() - began)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare', type=Path, help='freeze the plan and windows from the pinned archive; do not run search')
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    if args.prepare:
        if PLAN.exists() or WINDOWS.exists():
            raise ValueError('Refusing to replace the frozen experiment fixtures')
        plan = make_plan()
        PLAN.write_text(json.dumps(plan, indent=2) + '\n')
        windows = build_windows(args.prepare, plan)
        WINDOWS.write_text(json.dumps(windows, indent=2) + '\n')
        print(json.dumps(dict(plan_sha256=digest(PLAN), windows_sha256=digest(WINDOWS))))
    else:
        result = run()
        if args.save_results:
            args.save_results.write_text(json.dumps(result, indent=2) + '\n')
        print(json.dumps({k: v for k, v in result.items() if k != 'controls'}, indent=2))
