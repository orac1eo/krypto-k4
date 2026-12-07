"""Enumerate all surviving progressive-primer key completions exactly."""

import argparse
from copy import deepcopy
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from time import perf_counter

from english_model import DATA
from fourgram_model import score
from period26_bound import source_data
from progressive_catalogue import summarize
from progressive_catalogue_batch import Batch

CENSUS = DATA/'progressive-catalogue-batch.json'


def completions(ciphertext, cribs, plain, cipher, period, drift):
    key = [None]*period
    for position, letter in cribs:
        i = position-1
        value = (cipher.index(ciphertext[i])-plain.index(letter)-drift*(i//period))%26
        if key[i%period] not in (None, value):
            raise ValueError('Incompatible progressive alphabet pair')
        key[i%period] = value
    free = [i for i, value in enumerate(key) if value is None]
    for assignment, offsets in enumerate(product(range(26), repeat=len(free))):
        complete = key.copy()
        for phase, value in zip(free, offsets):
            complete[phase] = value
        reading = ''.join(plain[(cipher.index(letter)-complete[i%period]-drift*(i//period))%26]
                          for i, letter in enumerate(ciphertext))
        # Independent advancing phase/cycle encoder checks the complete reading.
        encoded = []
        phase = cycle = 0
        for letter in reading:
            encoded.append(cipher[(plain.index(letter)+complete[phase]+drift*cycle)%26])
            phase += 1
            if phase == period:
                phase = 0
                cycle += 1
        if ''.join(encoded) != ciphertext or any(reading[i-1] != letter for i, letter in cribs):
            raise AssertionError('Complete progressive key fails verification')
        yield dict(assignment_index=assignment, free_slots=free, offsets=list(offsets),
                   key=complete, reading=reading,
                   score=score(reading, {i-1 for i, _ in cribs}))


def rank_order(row):
    return (-row['score'], row['period'], row['drift'], row['plaintext_id'],
            row['ciphertext_id'], row['assignment_index'])


def run():
    began = perf_counter()
    census = json.loads(CENSUS.read_text())
    if not census['complete'] or [row['period'] for row in census['periods']] != list(range(1, 19)):
        raise ValueError('Expected a complete Stage 68 census')
    ciphertext, cribs, alphabets, _, entries = source_data()
    if sha256(('\n'.join(alphabets)+'\n').encode('ascii')).hexdigest() != census['catalogue_sha256']:
        raise ValueError('Alphabet catalogue differs from the census')
    batch = Batch(ciphertext, cribs, alphabets)
    records = []
    pair_labels = 0
    try:
        for period in (17, 18):
            raw = batch.request(period, perf_counter()+120)
            checked = summarize(deepcopy(raw), ciphertext, cribs, alphabets)
            expected = next(row for row in census['periods'] if row['period'] == period)
            if checked['free_slots'] != expected['free_slots'] or checked['drifts'] != expected['drifts']:
                raise AssertionError('Regenerated membership hashes or witnesses differ from Stage 68')
            for row in raw['drifts']:
                for left, right in row['groups']:
                    for a, b in product(left, right):
                        pair_labels += 1
                        for completion in completions(ciphertext, cribs, alphabets[a], alphabets[b], period, row['drift']):
                            records.append(dict(period=period, drift=row['drift'], plaintext_id=a,
                                                ciphertext_id=b, plain_alphabet=alphabets[a],
                                                cipher_alphabet=alphabets[b], **completion))
    finally:
        batch.close()
    if pair_labels != 288 or len(records) != 7188:
        raise AssertionError('Completed scope differs from the exact census')
    identities = [(row['period'], row['drift'], row['plaintext_id'], row['ciphertext_id'], row['assignment_index']) for row in records]
    if len(set(identities)) != len(identities):
        raise AssertionError('Duplicate labelled completion')
    records.sort(key=rank_order)
    best = records[0]
    return dict(scope='all 7188 labelled p17/p18 progressive completions in Stage68; no quotient',
                pair_labels=pair_labels, completions=len(records),
                by_period={str(p): sum(row['period']==p for row in records) for p in (17, 18)},
                distinct_readings=len({row['reading'] for row in records}),
                best=dict(best, plain_keyword_recipe=entries[best['plain_alphabet']],
                          cipher_keyword_recipe=entries[best['cipher_alphabet']]),
                records=records, seconds=perf_counter()-began,
                census_sha256=sha256(CENSUS.read_bytes()).hexdigest(),
                source_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                model_counts_sha256=sha256((DATA/'english-fourgrams.txt').read_bytes()).hexdigest(),
                reference_sha256=census['reference_sha256'], catalogue_sha256=census['catalogue_sha256'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({key: value for key, value in result.items() if key != 'records'}, indent=2))
