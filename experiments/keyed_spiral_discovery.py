"""Blind column-order recovery on three new fixed held-out passages."""
import argparse
import hashlib
from itertools import permutations
import json
from pathlib import Path
from random import Random
from time import perf_counter
from zipfile import ZipFile

from english_model import ARCHIVE_SHA256, DATA, HELD_OUT, archive_letters
from fourgram_model import score
from keyed_spiral_completions import run_jobs
from keyed_spiral_periodic import composed_route
from keyed_spiral_periods import rules, verdict
from material_clue import CONVENTIONS

WINDOWS = DATA / 'english-discovery-windows.json'


def rebuild(archive_path):
    if hashlib.sha256(archive_path.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError('Unexpected archive hash')
    prior = []
    for name in json.loads((DATA/'english-windows.json').read_text()):
        work, offset = name.split('@')
        prior.append((work, int(offset)))
    prior += [(sample['work'], sample['start']) for sample in
              json.loads((DATA/'english-validation-windows.json').read_text())['samples']]
    samples = []
    with ZipFile(archive_path) as archive:
        for work in HELD_OUT:
            letters = archive_letters(archive, work)
            start = (len(letters)-97)//16
            if any(w == work and max(start, other) < min(start+97, other+97) for w, other in prior):
                raise AssertionError('New passage overlaps an earlier research window')
            samples.append({'work': work, 'start': start, 'sample': f'{work}@{start}',
                            'text': letters[start:start+97].decode('ascii')})
    result = {'archive_sha256': ARCHIVE_SHA256, 'selection': 'floor((normalized_length-97)/16)',
              'normalization': 'omit first line; retain uppercase ASCII letters',
              'disjoint_from_sha256': {name: hashlib.sha256((DATA/name).read_bytes()).hexdigest()
                                      for name in ('english-windows.json', 'english-validation-windows.json')},
              'samples': samples}
    WINDOWS.write_text(json.dumps(result, indent=2)+'\n')


def plant(truth, trial):
    rng = Random(51013+trial)
    order = tuple(rng.sample(range(8), 8))
    key = [rng.randrange(26) for _ in range(26)]
    convention = trial % 8
    plain, cipher, sign = CONVENTIONS[convention]
    route = composed_route(97, order)
    ciphertext = ''.join(cipher[(key[i % 26]-sign*plain.index(truth[i])) % 26] for i in route)
    cribs = [(i, truth[i-1]) for i in list(range(22, 35))+list(range(64, 75))]
    return ciphertext, cribs, order, key, convention


def fit_orders(ciphertext, cribs):
    """Receive observations only: neither planted order nor truth is consulted."""
    spec = rules(cribs, 26)
    cipher_ranks = [[cipher.index(ch) for ch in ciphertext] for _, cipher, _ in CONVENTIONS]
    plain_ranks = [[sign*plain.index(ch) for _, ch in cribs] for plain, _, sign in CONVENTIONS]
    jobs, parents = [], []
    digest = hashlib.sha256()
    for order_index, order in enumerate(permutations(range(8))):
        route = composed_route(97, order)
        inverse = [0]*97
        for j, i in enumerate(route):
            inverse[i] = j
        for convention, (cipher, plain) in enumerate(zip(cipher_ranks, plain_ranks)):
            values = [(cipher[inverse[i-1]]+p) % 26 for (i, _), p in zip(cribs, plain)]
            status = verdict(values, spec)
            digest.update(bytes([status]))
            if status & 2:
                key = ['?']*26
                for (i, _), value in zip(cribs, values):
                    key[(i-1) % 26] = chr(65+value)
                jobs.append({'ciphertext': ciphertext, 'cribs': cribs, 'route': route,
                             'convention': convention, 'key_mask': ''.join(key)})
                parents.append({'order_index': order_index, 'convention': convention})
    return jobs, parents, digest.hexdigest()


def trial_result(sample, trial):
    started = perf_counter()
    truth = sample['text']
    ciphertext, cribs, order, key, convention = plant(truth, trial)
    jobs, parents, fit_digest = fit_orders(ciphertext, cribs)
    fit_seconds = perf_counter()-started
    result = run_jobs(jobs)
    known = {i-1 for i, _ in cribs}
    truth_score = score(truth, known)
    true_order_index = next(i for i, candidate in enumerate(permutations(range(8))) if candidate == order)
    true_parent = parents.index({'order_index': true_order_index, 'convention': convention})
    if any(ch != '?' and ord(ch)-65 != value for ch, value in zip(jobs[true_parent]['key_mask'], key)):
        raise AssertionError('The planted key is absent from the recovered affine space')
    best = result['top100'][0]
    parent_digest = hashlib.sha256()
    for parent, winner in zip(parents, result['best_per_parent']):
        parent_digest.update((json.dumps([parent, winner], separators=(',', ':'))+'\n').encode('ascii'))
    top = [{**entry, **parents[entry['parent']]} for entry in result['top100']]
    return {'trial': trial, 'sample': sample['sample'], 'seed': 51013+trial,
            'truth': truth, 'ciphertext': ciphertext, 'cribs': cribs, 'planted_order': order,
            'planted_key': key, 'planted_convention': convention, 'settings': 40320*8,
            'fitting_parents': len(jobs), 'completions': len(jobs)*26**3,
            'truth_score': truth_score, 'exact': best['reading'] == truth,
            'hidden_correct': sum(a == b for i, (a, b) in enumerate(zip(best['reading'], truth)) if i not in known),
            'parents_whose_best_outscores_truth': sum(r['score'] > truth_score for r in result['best_per_parent']),
            'true_parent_best': result['best_per_parent'][true_parent], 'top100': top,
            'fit_outcome_sha256': fit_digest, 'parent_winners_sha256': parent_digest.hexdigest(),
            'fit_seconds': fit_seconds, 'native_seconds': result['native_seconds'], 'seconds': perf_counter()-started}


def run():
    windows = json.loads(WINDOWS.read_text())
    trials = []
    for trial, sample in enumerate(windows['samples']):
        result = trial_result(sample, trial)
        trials.append(result)
        print(json.dumps({key: result[key] for key in ('trial', 'sample', 'fitting_parents', 'completions',
                                                       'exact', 'hidden_correct', 'seconds')}), flush=True)
    return {'window_sha256': hashlib.sha256(WINDOWS.read_bytes()).hexdigest(),
            'model_counts_sha256': hashlib.sha256((DATA/'english-fourgrams.txt').read_bytes()).hexdigest(),
            'disclosed': 'mechanism, widths, period26 and 24 plaintext positions; order/key/convention withheld',
            'trials': trials}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    if args.archive:
        rebuild(args.archive)
    result = run()
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
