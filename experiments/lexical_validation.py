"""Validate fixed lexical refinement on nine prespecified disjoint passages."""

import argparse
import hashlib
import json
from pathlib import Path
from random import Random
from string import ascii_uppercase
from zipfile import ZipFile

from english_model import ARCHIVE_SHA256, DATA, HELD_OUT, archive_letters, heldout_windows
from fourgram_model import score as fourgram_score
from lexical_model import trained_model
from lexical_refinement import refine
from native_wheel_search import run_jobs
from periods import DEFAULT_INPUT, read_cribs
from two_carry_controls import encode


WINDOWS = DATA / 'english-validation-windows.json'


def rebuild(archive_path):
    if hashlib.sha256(archive_path.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError('Unexpected archive SHA-256')
    prior = heldout_windows()
    samples = []
    with ZipFile(archive_path) as archive:
        for work in HELD_OUT:
            text = archive_letters(archive, work)
            prior_starts = [int(name.split('@')[1]) for name in prior if name.startswith(work + '@')]
            new_starts = []
            for numerator in (2, 4, 6):
                start = (len(text) - 97) * numerator // 8
                if any(max(start, other) < min(start+97, other+97) for other in prior_starts + new_starts):
                    raise AssertionError('Validation passage overlaps an existing passage')
                new_starts.append(start)
                samples.append({'sample': f'{work}@{start}', 'work': work, 'start': start,
                                'fraction_numerator': numerator, 'text': text[start:start+97].decode('ascii')})
    record = {'archive_sha256': ARCHIVE_SHA256, 'selection': 'floor((letters-97)*j/8), j=2,4,6',
              'normalization': 'omit first line and retain uppercase ASCII letters',
              'prior_windows_sha256': hashlib.sha256((DATA / 'english-windows.json').read_bytes()).hexdigest(),
              'samples': samples}
    WINDOWS.write_text(json.dumps(record, indent=2) + '\n')


def run():
    windows = json.loads(WINDOWS.read_text())
    _, public = read_cribs(DEFAULT_INPUT)
    known = {i-1 for i, _ in public}
    jobs = []
    records = []
    lexical = trained_model()
    hashes = {name: hashlib.sha256((DATA / name).read_bytes()).hexdigest()
              for name in ('english-fourgrams.txt', 'english-words.json')}
    for trial, sample in enumerate(windows['samples']):
        truth = sample['text']
        seed = 29013 + trial
        rng = Random(seed)
        alphabets = tuple(''.join(rng.sample(ascii_uppercase, 26)) for _ in range(2))
        setting = (3+trial, 7+trial, 5, 7, 9)
        ciphertext = encode(truth, alphabets, setting)
        cribs = [(i, truth[i-1]) for i, _ in public]
        jobs.append({'ciphertext': ciphertext, 'cribs': cribs, 'setting': setting,
                     'alphabets': alphabets, 'seed': seed})
        records.append({'trial': trial, 'sample': sample['sample'], 'truth': truth,
                        'ciphertext': ciphertext, 'cribs': cribs, 'setting': setting,
                        'true_alphabets': alphabets, 'seed': seed})
    native = run_jobs(jobs, restarts=3, proposals=30000)
    for record, candidate in zip(records, native):
        result = refine(record['ciphertext'], record['cribs'], record['setting'], candidate['alphabets'], lexical)
        truth = record['truth']
        record.update(native=candidate, refined=result, truth_fourgram_score=fourgram_score(truth, known),
                      truth_lexical_score=lexical.score(truth), native_exact=candidate['reading'] == truth,
                      refined_exact=result['reading'] == truth,
                      native_hidden_correct=sum(a == b for i, (a, b) in enumerate(zip(truth, candidate['reading'])) if i not in known),
                      refined_hidden_correct=sum(a == b for i, (a, b) in enumerate(zip(truth, result['reading'])) if i not in known))
        print(record['trial'], record['sample'], record['native_exact'], record['refined_exact'],
              record['native_hidden_correct'], record['refined_hidden_correct'],
              result['lexical_score'] - record['truth_lexical_score'], flush=True)
    if any(hashlib.sha256((DATA / name).read_bytes()).hexdigest() != digest for name, digest in hashes.items()):
        raise AssertionError('A language-model fixture changed during validation')
    return {'windows_source': str(WINDOWS.relative_to(DATA.parent)), 'model_sha256': hashes,
            'native_restarts': 3, 'native_proposals': 30000, 'lexical_max_steps': 20,
            'disclosed': 'correct schedule and observed-letter ranks', 'trials': records}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, help='rebuild validation passages from the pinned corpus')
    parser.add_argument('--save-readings', type=Path)
    args = parser.parse_args()
    if args.archive:
        rebuild(args.archive)
    result = run()
    if args.save_readings:
        args.save_readings.write_text(json.dumps(result, indent=2) + '\n')
