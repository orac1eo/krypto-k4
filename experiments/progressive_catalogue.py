"""Exact keyword-alphabet census for progressive primers, without quotients."""
import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
import subprocess
from tempfile import TemporaryDirectory, gettempdir
from time import perf_counter
from english_model import DATA
from periodic_keyword_alphabets import observed_ranks
from period26_bound import source_data
SOURCE = Path(__file__).with_suffix('.cpp')

def executable():
    target = Path(gettempdir()) / ('k4-progressive-catalogue-' + sha256(SOURCE.read_bytes()).hexdigest()[:20])
    if not target.exists():
        with TemporaryDirectory(prefix='k4-progressive-compile-') as directory:
            temporary = Path(directory) / 'engine'
            subprocess.run(['g++', '-O3', '-std=c++17', str(SOURCE), '-o', str(temporary)], check=True)
            temporary.replace(target)
    return target

def census(ciphertext, cribs, alphabets, period, ranks=None):
    positions = [position for position, _ in cribs]
    if positions != sorted(set(positions)) or any(position < 1 or position > len(ciphertext) for position in positions):
        raise ValueError('Crib positions must be strictly increasing and within the ciphertext')
    plain, cipher = observed_ranks(ciphertext, cribs, alphabets) if ranks is None else ranks
    lines = [f'{len(alphabets)} {len(cribs)}', ' '.join((str(p - 1) for p, _ in cribs))]
    lines += [' '.join(map(str, row)) for side in (plain, cipher) for row in side]
    result = subprocess.run([str(executable()), str(period)], input='\n'.join(lines) + '\n', capture_output=True, text=True, check=True)
    return json.loads(result.stdout)

def recover(ciphertext, cribs, plain, cipher, p, d):
    key = [None] * p
    for position, letter in cribs:
        i = position - 1
        value = (cipher.index(ciphertext[i]) - plain.index(letter) - d * (i // p)) % 26
        if key[i % p] not in (None, value):
            raise ValueError('Incompatible progressive alphabet pair')
        key[i % p] = value
    complete = [0 if value is None else value for value in key]
    reading = ''.join((plain[(cipher.index(c) - complete[i % p] - d * (i // p)) % 26] for i, c in enumerate(ciphertext)))
    rebuilt = ''.join((cipher[(plain.index(c) + complete[i % p] + d * (i // p)) % 26] for i, c in enumerate(reading)))
    if rebuilt != ciphertext or any((reading[i - 1] != c for i, c in cribs)):
        raise AssertionError('Witness verification failed')
    return dict(key_mask=key, complete_key=complete, reading=reading)

def summarize(raw, ciphertext, cribs, alphabets):
    p = raw['period']
    for row in raw['drifts']:
        groups = row['groups']
        row['alphabet_pairs'] = sum((len(a) * len(b) for a, b in groups))
        row['labelled_completions'] = row['alphabet_pairs'] * 26 ** len(raw['free_slots'])
        records = []
        for a, b in groups:
            records.append(dict(plaintext_alphabets=len(a), ciphertext_alphabets=len(b), alphabet_pairs=len(a) * len(b), first_plaintext_id=a[0], first_ciphertext_id=b[0], membership_sha256=sha256(json.dumps([a, b], separators=(',', ':')).encode()).hexdigest()))
        if groups:
            a, b = (groups[0][0][0], groups[0][1][0])
            row['witness'] = dict(plaintext_id=a, ciphertext_id=b, plain_alphabet=alphabets[a], cipher_alphabet=alphabets[b], **recover(ciphertext, cribs, alphabets[a], alphabets[b], p, row['drift']))
        row['groups'] = records
    return raw

def run():
    began = perf_counter()
    ciphertext, cribs, alphabets, _, _ = source_data()
    ranks = observed_ranks(ciphertext, cribs, alphabets)
    executable()
    pilot_start = perf_counter()
    pilot = summarize(census(ciphertext, cribs, alphabets, 5, ranks), ciphertext, cribs, alphabets)
    pilot_seconds = perf_counter() - pilot_start
    forecast = 18 * pilot_seconds
    periods = [pilot]
    if forecast <= 120:
        for p in [1, 2, 3, 4, *range(6, 19)]:
            periods.append(summarize(census(ciphertext, cribs, alphabets, p, ranks), ciphertext, cribs, alphabets))
            print('period', p, 'pairs', sum((r['alphabet_pairs'] for r in periods[-1]['drifts'])), flush=True)
    periods.sort(key=lambda r: r['period'])
    reference = json.loads((DATA / 'periodic-keyword-alphabets.json').read_text())
    for row in periods:
        expected = next((r for r in reference['periods'] if r['period'] == row['period']))
        if row['drifts'][0]['alphabet_pairs'] != expected['alphabet_pairs']:
            raise AssertionError('Drift-zero census differs from Stage54')
    return dict(scope='periods1..18, all26 drift labels; no quotient and no language completion', complete=len(periods) == 18, catalogue_size=len(alphabets), catalogue_sha256=reference['catalogue_sha256'], reference_sha256=reference['reference_sha256'], vocabulary_sha256=reference['vocabulary_sha256'], native_source_sha256=sha256(SOURCE.read_bytes()).hexdigest(), pilot_seconds=pilot_seconds, forecast_seconds=forecast, periods=periods, seconds=perf_counter() - began)
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'periods'}, indent=2))
