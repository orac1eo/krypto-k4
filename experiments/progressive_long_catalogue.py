"""Compact exact census of progressive catalogue primers 19 through 26."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import select
import subprocess
from tempfile import TemporaryDirectory, gettempdir
from time import perf_counter

from english_model import DATA
from period26_bound import source_data
from progressive_catalogue import recover
from progressive_catalogue_batch import Batch

SOURCE = Path(__file__).with_suffix('.cpp')
BUDGET_SECONDS = 120


def executable():
    target = Path(gettempdir()) / ('k4-progressive-long-' + sha256(SOURCE.read_bytes()).hexdigest()[:20])
    if not target.exists():
        with TemporaryDirectory(prefix='k4-progressive-long-') as directory:
            temporary = Path(directory)/'engine'
            subprocess.run(['g++', '-O3', '-std=c++17', str(SOURCE), '-o', str(temporary)], check=True)
            temporary.replace(target)
    return target


class LongBatch(Batch):
    def __init__(self, ciphertext, cribs, alphabets, binary=None):
        super().__init__(ciphertext, cribs, alphabets, binary or executable())

    def request(self, period, deadline):
        if not 19 <= period <= 26:
            raise ValueError('Period outside frozen long-primer scope')
        self.process.stdin.write(f'{period}\n'.encode('ascii'))
        self.process.stdin.flush()
        output = bytearray()
        while not output.endswith(b'\n'):
            remaining = deadline-perf_counter()
            if remaining <= 0 or not select.select([self.process.stdout], [], [], remaining)[0]:
                self.process.kill()
                self.process.wait()
                raise TimeoutError('Long-primer census reached its execution budget')
            block = os.read(self.process.stdout.fileno(), 65536)
            if not block:
                raise RuntimeError(self.process.stderr.read().decode('utf8'))
            output.extend(block)
        return json.loads(output)


def encoded(value):
    return json.dumps(value, separators=(',', ':')).encode('ascii')


def summarize(raw, ciphertext, cribs, alphabets, periodic_reference):
    if any(delta != 2 for delta in raw['cycle_differences']):
        raise AssertionError('The frozen layout no longer has two-cycle comparisons')
    for drift in range(13):
        if raw['drifts'][drift]['matches'] != raw['drifts'][drift+13]['matches']:
            raise AssertionError('Expected exact drift-parity membership identity')
    left, right = raw['plain_groups'], raw['cipher_groups']
    left_bytes, right_bytes = [encoded(row) for row in left], [encoded(row) for row in right]
    rows = []
    for entry in raw['drifts']:
        groups = []
        for a, b in entry['matches']:
            members_a, members_b = left[a], right[b]
            groups.append(dict(plaintext_alphabets=len(members_a), ciphertext_alphabets=len(members_b),
                               alphabet_pairs=len(members_a)*len(members_b), first_plaintext_id=members_a[0],
                               first_ciphertext_id=members_b[0],
                               membership_sha256=sha256(b'['+left_bytes[a]+b','+right_bytes[b]+b']').hexdigest()))
        count = sum(group['alphabet_pairs'] for group in groups)
        row = dict(drift=entry['drift'], alphabet_pairs=count,
                   labelled_completions=count*26**len(raw['free_slots']), groups=groups)
        if entry['matches']:
            a, b = entry['matches'][0]
            a, b = left[a][0], right[b][0]
            row['witness'] = dict(plaintext_id=a, ciphertext_id=b, plain_alphabet=alphabets[a],
                                  cipher_alphabet=alphabets[b], **recover(ciphertext, cribs, alphabets[a],
                                                                        alphabets[b], raw['period'], entry['drift']))
        rows.append(row)
    expected = next(row for row in periodic_reference['periods'] if row['period'] == raw['period'])
    expected_groups = [{key: value for key, value in group.items() if key != 'signature'} for group in expected['groups']]
    if rows[0]['alphabet_pairs'] != expected['alphabet_pairs'] or rows[0]['groups'] != expected_groups:
        raise AssertionError('Drift-zero counts or exact memberships differ from Stage54')
    return dict(period=raw['period'], forced_phases=raw['period']-len(raw['free_slots']),
                free_slots=raw['free_slots'], cycle_differences=raw['cycle_differences'],
                plain_signature_groups=len(left), cipher_signature_groups=len(right),
                plain_dictionary_sha256=sha256(encoded(left)).hexdigest(),
                cipher_dictionary_sha256=sha256(encoded(right)).hexdigest(),
                drift_parity_membership_verified=True, drifts=rows, native_seconds=raw['native_seconds'])


def run():
    binary = executable()
    began = perf_counter()
    deadline = began+BUDGET_SECONDS
    ciphertext, cribs, alphabets, _, _ = source_data()
    reference = json.loads((DATA/'periodic-keyword-alphabets.json').read_text())
    batch = LongBatch(ciphertext, cribs, alphabets, binary)
    setup_seconds = perf_counter()-began
    records, durations = [], []
    forecast = None
    stop_reason = None
    try:
        for period in (19, 26):
            started = perf_counter()
            raw = batch.request(period, deadline)
            records.append(summarize(raw, ciphertext, cribs, alphabets, reference))
            durations.append(perf_counter()-started)
        pilot_seconds = perf_counter()-began
        forecast = pilot_seconds+6*max(durations)
        if forecast <= BUDGET_SECONDS:
            for period in range(20, 26):
                records.append(summarize(batch.request(period, deadline), ciphertext, cribs, alphabets, reference))
                print('period', period, 'pairs', sum(row['alphabet_pairs'] for row in records[-1]['drifts']), flush=True)
        else:
            stop_reason = 'pilot forecast exceeds the frozen120-second gate'
    except TimeoutError:
        stop_reason = 'execution deadline reached; only completed periods retained'
        pilot_seconds = perf_counter()-began
    finally:
        batch.close()
    records.sort(key=lambda row: row['period'])
    return dict(scope='periods19..26; all26drifts; catalogue labels retained without quotient or completion',
                complete=len(records)==8, stop_reason=stop_reason, budget_seconds=BUDGET_SECONDS,
                setup_seconds=setup_seconds, pilot_seconds=pilot_seconds, pilot_period_seconds=durations,
                forecast_seconds=forecast, seconds=perf_counter()-began, periods=records,
                catalogue_size=len(alphabets), catalogue_sha256=reference['catalogue_sha256'],
                reference_sha256=reference['reference_sha256'], vocabulary_sha256=reference['vocabulary_sha256'],
                input_sha256=sha256(batch.payload).hexdigest(), input_bytes=len(batch.payload),
                native_source_sha256=sha256(SOURCE.read_bytes()).hexdigest(),
                controller_source_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                periodic_census_sha256=sha256((DATA/'periodic-keyword-alphabets.json').read_bytes()).hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({key: value for key, value in result.items() if key != 'periods'}, indent=2))
