"""Exact fourgram completion of all progressive length-23 catalogue parents."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from time import perf_counter

from english_model import DATA
from period24_keyword_completion import run_jobs
from period26_bound import source_data
from periodic_keyword_alphabets import recover as periodic_recover
from progressive_catalogue import recover as progressive_recover
from progressive_long_catalogue import LongBatch, summarize

CENSUS = DATA/'progressive-long-catalogue.json'


def corrected_job(ciphertext, cribs, plain, cipher, drift):
    corrected = ''.join(cipher[(cipher.index(letter)-drift*(i//23))%26]
                        for i, letter in enumerate(ciphertext))
    key = periodic_recover(corrected, cribs, plain, cipher, 23)['key_mask']
    if key != progressive_recover(ciphertext, cribs, plain, cipher, 23, drift)['key_mask']:
        raise AssertionError('Ciphertext correction changes forced primer values')
    return dict(ciphertext=corrected, cribs=cribs, plain_alphabet=plain,
                cipher_alphabet=cipher, key_mask=key)


def encode(reading, plain, cipher, key, drift):
    output = []
    phase = cycle = 0
    for letter in reading:
        output.append(cipher[(plain.index(letter)+key[phase]+drift*cycle)%26])
        phase += 1
        if phase == len(key):
            phase = 0
            cycle += 1
    return ''.join(output)


def verify_original(result, ciphertext, cribs, plain, cipher, drift):
    if encode(result['reading'], plain, cipher, result['key'], drift) != ciphertext:
        raise AssertionError('Optimum fails original progressive re-encryption')
    if any(result['reading'][i-1] != letter for i, letter in cribs):
        raise AssertionError('Optimum fails original clues')


def attach_mates(records, alphabets, ciphertext, cribs):
    ids = {alphabet: i for i, alphabet in enumerate(alphabets)}
    parents = {(row['drift'], row['plaintext_id'], row['ciphertext_id']): i for i, row in enumerate(records)}
    for row in records:
        plain, cipher = row['plain_alphabet'], row['cipher_alphabet']
        mate = parents[(-row['drift']%26, ids[plain[::-1]], ids[cipher[::-1]])]
        parity = parents[((row['drift']+13)%26, row['plaintext_id'], row['ciphertext_id'])]
        other = records[mate]
        if other['score'] != row['score']:
            raise AssertionError('Reversal mates have different exact optimum scores')
        mapped = dict(reading=row['reading'], key=[-value%26 for value in row['key']])
        verify_original(mapped, ciphertext, cribs, plain[::-1], cipher[::-1], -row['drift']%26)
        assignment = 0
        for phase in range(11, 17):
            assignment = 26*assignment+mapped['key'][phase]
        row.update(reverse_mate_parent=mate, parity_mate_parent=parity,
                   reverse_mapped_assignment_index=assignment,
                   reverse_chosen_reading_matches=other['reading']==row['reading'])


def controls(alphabets, positions):
    # Reused held-out windows: these are conditional mechanics controls, not
    # new blind English recovery or evidence for unknown alphabet discovery.
    windows = list(json.loads((DATA/'english-windows.json').read_text()).items())[:3]
    jobs, records = [], []
    for trial, (name, truth) in enumerate(windows):
        rng = Random(73013+trial)
        plain, cipher = [rng.choice(alphabets) for _ in range(2)]
        key = [rng.randrange(26) for _ in range(23)]
        drift = (1, 13, 25)[trial]
        ciphertext = encode(truth, plain, cipher, key, drift)
        cribs = [(i, truth[i-1]) for i in positions]
        jobs.append(corrected_job(ciphertext, cribs, plain, cipher, drift))
        records.append(dict(sample=name, seed=73013+trial, truth=truth, plain_alphabet=plain,
                            cipher_alphabet=cipher, drift=drift, ciphertext=ciphertext, cribs=cribs,
                            planted_key=key))
    results, seconds = run_jobs(jobs)
    for record, result in zip(records, results):
        verify_original(result, record['ciphertext'], record['cribs'], record['plain_alphabet'],
                        record['cipher_alphabet'], record['drift'])
        record.update(result=result, exact=result['reading']==record['truth'])
    return dict(trials=records, native_seconds=seconds,
                windows_sha256=sha256((DATA/'english-windows.json').read_bytes()).hexdigest())


def run():
    began = perf_counter()
    census = json.loads(CENSUS.read_text())
    if not census['complete']:
        raise ValueError('Stage72 census is incomplete')
    ciphertext, cribs, alphabets, _, entries = source_data()
    batch = LongBatch(ciphertext, cribs, alphabets)
    try:
        raw = batch.request(23, perf_counter()+120)
    finally:
        batch.close()
    periodic = json.loads((DATA/'periodic-keyword-alphabets.json').read_text())
    checked = summarize(raw, ciphertext, cribs, alphabets, periodic)
    expected = next(row for row in census['periods'] if row['period']==23)
    if checked['drifts'] != expected['drifts'] or checked['free_slots'] != list(range(11, 17)):
        raise AssertionError('Parent memberships differ from the frozen census')
    jobs, parents = [], []
    for row in raw['drifts']:
        for left, right in row['matches']:
            for a in raw['plain_groups'][left]:
                for b in raw['cipher_groups'][right]:
                    jobs.append(corrected_job(ciphertext, cribs, alphabets[a], alphabets[b], row['drift']))
                    parents.append(dict(drift=row['drift'], plaintext_id=a, ciphertext_id=b,
                                        plain_alphabet=alphabets[a], cipher_alphabet=alphabets[b]))
    if len(parents)!=80:
        raise AssertionError('Expected all80 labelled parents')
    results, native_seconds = run_jobs(jobs)
    records = []
    for parent, result in zip(parents, results):
        verify_original(result, ciphertext, cribs, parent['plain_alphabet'], parent['cipher_alphabet'], parent['drift'])
        records.append(dict(parent, **result))
    records.sort(key=lambda row: (-row['score'], row['drift'], row['plaintext_id'], row['ciphertext_id'], row['assignment_index']))
    attach_mates(records, alphabets, ciphertext, cribs)
    best = records[0]
    result = dict(parents=80, implicit_completions=80*26**6, records=records,
                  best=dict(best, plain_keyword_recipe=entries[best['plain_alphabet']], cipher_keyword_recipe=entries[best['cipher_alphabet']]),
                  native_seconds=native_seconds, seconds_before_controls=perf_counter()-began,
                  dp_transitions=sum(row['transitions'] for row in records),
                  factor_evaluations=sum(row['factor_evaluations'] for row in records),
                  distinct_optimum_readings=len({row['reading'] for row in records}),
                  census_sha256=sha256(CENSUS.read_bytes()).hexdigest(),
                  source_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                  native_engine_sha256=sha256(Path(__file__).with_name('period24_complete.cpp').read_bytes()).hexdigest(),
                  model_counts_sha256=sha256((DATA/'english-fourgrams.txt').read_bytes()).hexdigest())
    result['controls'] = controls(alphabets, [i for i, _ in cribs])
    result['seconds'] = perf_counter()-began
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({key: value for key, value in result.items() if key not in ('records', 'controls')}, indent=2))
