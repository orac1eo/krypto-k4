"""Known published K2/K3 plaintext controls with column order and key withheld."""
import argparse
import hashlib
import json
from pathlib import Path
from random import Random
import re
from time import perf_counter
from itertools import permutations

from english_model import DATA
from fourgram_model import score
from k3 import encrypt as encrypt_k3
from keyed_spiral_completions import run_jobs
from keyed_spiral_discovery import fit_orders
from keyed_spiral_periodic import composed_route
from material_clue import CONVENTIONS
from morse_author_controls import corrected_k2, PASSAGE_SHA256
from periods import ALPHABETS

FIXTURE = DATA/'kryptos-discovery-windows.json'
K2_SOURCE_HASH = 'e06f061ef6a8b8988694dd9fe51ebfc6ce0e81628008df214b47f60395d52bcb'


def rebuild(k2_page):
    raw = k2_page.read_bytes()
    if hashlib.sha256(raw).hexdigest() != K2_SOURCE_HASH:
        raise ValueError('K2 source bytes differ from the reviewed snapshot')
    paragraph = corrected_k2(k2_page)[0]
    copper = re.sub('[^A-Z]', '', re.search(r'VFPJUDEEHZ[A-Z?\s]+EWJLLAETG', raw.decode('latin1')).group())
    corrected = copper[:-8]+'S'+copper[-8:]
    alphabet, key = ALPHABETS['KRYPTOS'], 'ABSCISSA'
    plaintext = ''.join(alphabet[(alphabet.index(ch)-alphabet.index(key[i % 8])) % 26]
                        for i, ch in enumerate(corrected))
    if plaintext != paragraph or hashlib.sha256(plaintext.encode('ascii')).hexdigest() != PASSAGE_SHA256['k2']:
        raise AssertionError('Corrected K2 decryption differs from the published paragraph')
    k3 = json.loads((DATA/'k3.json').read_text())
    if encrypt_k3(k3['plaintext']) != k3['ciphertext']:
        raise AssertionError('K3 worksheet reproduction failed')
    sources = [{'name': 'K2', 'plaintext': plaintext, 'engraved_ciphertext_letters': copper,
                'corrected_ciphertext_letters': corrected, 'source': 'https://www.elonka.com/kryptos/CorrectedK2Announcement.html',
                'source_sha256': K2_SOURCE_HASH},
               {'name': 'K3', 'plaintext': k3['plaintext'], 'ciphertext': k3['ciphertext'],
                'sources': k3['sources'], 'fixture_sha256': hashlib.sha256((DATA/'k3.json').read_bytes()).hexdigest()}]
    samples = []
    for source in sources:
        text = source['plaintext']
        source['plaintext_sha256'] = hashlib.sha256(text.encode('ascii')).hexdigest()
        for start in (0, 97, 194):
            sample = text[start:start+97]
            if len(sample) != 97:
                raise AssertionError('Source is too short for a declared window')
            samples.append({'sample': f'{source["name"]}@{start}', 'start': start,
                            'source': source['name'], 'text': sample})
    FIXTURE.write_text(json.dumps({'selection': 'offsets0,97,194 in K2 then K3; no padding or spelling cleanup',
                                  'sources': sources, 'samples': samples}, indent=2)+'\n')


def plant(truth, trial):
    rng = Random(52013+trial)
    order = tuple(rng.sample(range(8), 8))
    key = [rng.randrange(26) for _ in range(26)]
    convention = trial % 8
    plain, cipher, sign = CONVENTIONS[convention]
    route = composed_route(97, order)
    ciphertext = ''.join(cipher[(key[i % 26]-sign*plain.index(truth[i])) % 26] for i in route)
    cribs = [(i, truth[i-1]) for i in list(range(22, 35))+list(range(64, 75))]
    return ciphertext, cribs, order, key, convention


def evaluate(sample, trial):
    started = perf_counter()
    truth = sample['text']
    ciphertext, cribs, order, key, convention = plant(truth, trial)
    jobs, parents, fit_digest = fit_orders(ciphertext, cribs)
    fit_seconds = perf_counter()-started
    result = run_jobs(jobs)
    known = {i-1 for i, _ in cribs}
    truth_score = score(truth, known)
    order_index = next(i for i, candidate in enumerate(permutations(range(8))) if candidate == order)
    true_parent = parents.index({'order_index': order_index, 'convention': convention})
    if any(ch != '?' and ord(ch)-65 != value for ch, value in zip(jobs[true_parent]['key_mask'], key)):
        raise AssertionError('Planted key missing from the recovered key space')
    digest = hashlib.sha256()
    for parent, winner in zip(parents, result['best_per_parent']):
        digest.update((json.dumps([parent, winner], separators=(',', ':'))+'\n').encode('ascii'))
    best = result['top100'][0]
    return {'trial': trial, 'sample': sample['sample'], 'seed': 52013+trial,
            'truth': truth, 'ciphertext': ciphertext, 'cribs': cribs, 'planted_order': order,
            'planted_key': key, 'planted_convention': convention, 'settings': 40320*8,
            'fitting_parents': len(jobs), 'completions': len(jobs)*26**3,
            'truth_score': truth_score, 'exact': best['reading'] == truth,
            'hidden_correct': sum(a == b for i, (a, b) in enumerate(zip(best['reading'], truth)) if i not in known),
            'parents_whose_best_outscores_truth': sum(r['score'] > truth_score for r in result['best_per_parent']),
            'true_parent_best': result['best_per_parent'][true_parent],
            'top100': [{**r, **parents[r['parent']]} for r in result['top100']],
            'fit_outcome_sha256': fit_digest, 'parent_winners_sha256': digest.hexdigest(),
            'fit_seconds': fit_seconds, 'native_seconds': result['native_seconds'], 'seconds': perf_counter()-started}


def run():
    trials = []
    for trial, sample in enumerate(json.loads(FIXTURE.read_text())['samples']):
        result = evaluate(sample, trial)
        trials.append(result)
        print(json.dumps({k: result[k] for k in ('trial', 'sample', 'fitting_parents', 'completions',
                                                'exact', 'hidden_correct', 'seconds')}), flush=True)
    return {'windows_sha256': hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),
            'model_counts_sha256': hashlib.sha256((DATA/'english-fourgrams.txt').read_bytes()).hexdigest(),
            'evaluation_exposure': 'published K2/K3; previously used in repository diagnostics; not unseen validation',
            'trials': trials}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--k2-page', type=Path)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    if args.k2_page:
        rebuild(args.k2_page)
    result = run()
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
