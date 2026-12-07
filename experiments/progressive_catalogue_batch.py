"""Shared-input progressive catalogue census with a fixed wall-time gate."""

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
from periodic_keyword_alphabets import observed_ranks
from progressive_catalogue import summarize

SOURCE = Path(__file__).with_suffix('.cpp')
BUDGET_SECONDS = 120


def executable():
    target = Path(gettempdir()) / ('k4-progressive-batch-' + sha256(SOURCE.read_bytes()).hexdigest()[:20])
    if not target.exists():
        with TemporaryDirectory(prefix='k4-progressive-batch-') as directory:
            temporary = Path(directory) / 'engine'
            subprocess.run(['g++', '-O3', '-std=c++17', str(SOURCE), '-o', str(temporary)], check=True)
            temporary.replace(target)
    return target


class Batch:
    def __init__(self, ciphertext, cribs, alphabets, binary=None):
        positions = [p for p, _ in cribs]
        if positions != sorted(set(positions)) or any(p < 1 or p > len(ciphertext) for p in positions):
            raise ValueError('Expected strictly increasing in-range crib positions')
        ranks = observed_ranks(ciphertext, cribs, alphabets)
        lines = [f'{len(alphabets)} {len(cribs)}', ' '.join(str(p-1) for p in positions)]
        lines += [' '.join(map(str, row)) for side in ranks for row in side]
        self.payload = ('\n'.join(lines)+'\n').encode('ascii')
        self.process = subprocess.Popen([str(binary or executable())], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.process.stdin.write(self.payload)
        self.process.stdin.flush()

    def request(self, period, deadline):
        if not 1 <= period <= 18:
            raise ValueError('Period outside frozen scope')
        self.process.stdin.write(f'{period}\n'.encode('ascii'))
        self.process.stdin.flush()
        output = bytearray()
        while not output.endswith(b'\n'):
            remaining = deadline-perf_counter()
            if remaining <= 0 or not select.select([self.process.stdout], [], [], remaining)[0]:
                self.process.kill()
                self.process.wait()
                raise TimeoutError('Shared-input census reached its execution budget')
            block = os.read(self.process.stdout.fileno(), 65536)
            if not block:
                raise RuntimeError(self.process.stderr.read().decode('utf8'))
            output.extend(block)
        return json.loads(output)

    def close(self):
        self.process.stdin.close()
        if self.process.poll() is None:
            self.process.wait()
        self.process.stdout.close()
        self.process.stderr.close()


def run():
    binary = executable()
    began = perf_counter()
    deadline = began+BUDGET_SECONDS
    ciphertext, cribs, alphabets, _, _ = source_data()
    batch = Batch(ciphertext, cribs, alphabets, binary)
    setup_seconds = perf_counter()-began
    periods = []
    forecast = None
    stop_reason = None
    try:
        for p in (5, 6):
            periods.append(summarize(batch.request(p, deadline), ciphertext, cribs, alphabets))
        pilot_seconds = perf_counter()-began
        forecast = pilot_seconds+16*sum(row['native_seconds'] for row in periods)/2
        if forecast <= BUDGET_SECONDS:
            for p in (1, 2, 3, 4, *range(7, 19)):
                periods.append(summarize(batch.request(p, deadline), ciphertext, cribs, alphabets))
                print('period', p, 'pairs', sum(row['alphabet_pairs'] for row in periods[-1]['drifts']), flush=True)
        else:
            stop_reason = 'pilot forecast exceeded the fixed 120-second gate'
    except TimeoutError:
        stop_reason = 'execution deadline reached; only complete period records retained'
        pilot_seconds = perf_counter()-began
    finally:
        batch.close()
    periods.sort(key=lambda row: row['period'])
    original = json.loads((DATA/'periodic-keyword-alphabets.json').read_text())
    previous = json.loads((DATA/'progressive-catalogue.json').read_text())
    for row in periods:
        zero = next(item for item in original['periods'] if item['period'] == row['period'])
        if row['drifts'][0]['alphabet_pairs'] != zero['alphabet_pairs']:
            raise AssertionError('Zero drift differs from the periodic census')
        if row['period'] == 5 and row['drifts'] != previous['periods'][0]['drifts']:
            raise AssertionError('Shared-input p5 census differs from Stage67')
    return dict(scope='periods1..18 and all26 drift labels; shared rank input; no quotient',
                complete=len(periods)==18, stop_reason=stop_reason, budget_seconds=BUDGET_SECONDS,
                setup_seconds=setup_seconds, pilot_seconds=pilot_seconds, forecast_seconds=forecast,
                seconds=perf_counter()-began, periods=periods,
                catalogue_size=len(alphabets), catalogue_sha256=original['catalogue_sha256'],
                reference_sha256=original['reference_sha256'], vocabulary_sha256=original['vocabulary_sha256'],
                input_sha256=sha256(batch.payload).hexdigest(), input_bytes=len(batch.payload),
                native_source_sha256=sha256(SOURCE.read_bytes()).hexdigest(),
                controller_source_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                previous_census_sha256=sha256((DATA/'progressive-catalogue.json').read_bytes()).hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({key: value for key, value in result.items() if key != 'periods'}, indent=2))
