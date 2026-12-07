"""Run native fixed-placement annealing batches and verify every result in Python."""

import hashlib
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory, gettempdir

from fourgram_model import fourgram_table, score
from two_carry_controls import encode


SOURCE = Path(__file__).with_name('wheel_anneal.cpp')


def executable():
    digest = hashlib.sha256(SOURCE.read_bytes()).hexdigest()[:20]
    target = Path(gettempdir()) / ('k4-wheel-anneal-' + digest)
    if not target.exists():
        with TemporaryDirectory(prefix='k4-wheel-build-') as directory:
            temporary = Path(directory) / 'anneal'
            subprocess.run(['g++', '-O3', '-std=c++17', str(SOURCE), '-o', str(temporary)], check=True)
            temporary.replace(target)
    return target


def run_jobs(jobs, restarts=3, proposals=3000, warm_start=False):
    """Jobs supply ciphertext, cribs, setting, alphabets and an unsigned seed."""
    if restarts < 1 or proposals < 0:
        raise ValueError('Expected positive restarts and nonnegative proposals')
    weights = fourgram_table()
    lines = [str(len(weights)), ' '.join(map(str, weights)), str(len(jobs))]
    for job in jobs:
        ciphertext, cribs = job['ciphertext'], job['cribs']
        setting, alphabets = job['setting'], job['alphabets']
        if len(ciphertext) < 4 or any(c not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' for c in ciphertext):
            raise ValueError('Expected an uppercase ciphertext of at least four letters')
        if len(alphabets) != 2 or any(sorted(a) != list('ABCDEFGHIJKLMNOPQRSTUVWXYZ') for a in alphabets):
            raise ValueError('Expected two alphabet permutations')
        if not 0 <= job['seed'] < 2**64:
            raise ValueError('Expected an unsigned 64-bit seed')
        if any(not 1 <= i <= len(ciphertext) or p not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' for i, p in cribs):
            raise ValueError('Invalid plaintext observation')
        q, r, a, b, d = setting
        if q < 1 or r < 1:
            raise ValueError('Counter periods must be positive')
        shifts = [(a*i + b*(i//q) + d*(i//r)) % 26 for i in range(len(ciphertext))]
        known = ({p for _, p in cribs}, {ciphertext[i-1] for i, _ in cribs})
        lines.extend([f'{len(ciphertext)} {restarts} {proposals} {int(warm_start)} {job["seed"]}',
                      ' '.join(str(ord(c)-65) for c in ciphertext), ' '.join(map(str, shifts))])
        lines.extend(' '.join(str(ord(c)-65) for c in alphabet) for alphabet in alphabets)
        for alphabet, letters in zip(alphabets, known):
            free = [i for i, letter in enumerate(alphabet) if letter not in letters]
            lines.append(' '.join(map(str, [len(free), *free])))
        fixed = {i-1 for i, _ in cribs}
        starts = [i for i in range(len(ciphertext)-3) if any(j not in fixed for j in range(i, i+4))]
        lines.append(' '.join(map(str, [len(starts), *starts])))
    completed = subprocess.run([str(executable())], input='\n'.join(lines)+'\n', text=True,
                               capture_output=True, check=True)
    rows = completed.stdout.splitlines()
    if len(rows) != len(jobs):
        raise AssertionError('Native engine returned the wrong number of jobs')
    results = []
    for job, row in zip(jobs, rows):
        value, plain, cipher, reading = row.split()
        value = int(value)
        alphabets = [plain, cipher]
        known = {i-1 for i, _ in job['cribs']}
        if score(reading, known) != value or encode(reading, alphabets, job['setting']) != job['ciphertext']:
            raise AssertionError('Native score or ciphertext verification failed')
        if any(reading[i-1] != p for i, p in job['cribs']):
            raise AssertionError('Native reading violates the public plaintext')
        observed = ({p for _, p in job['cribs']}, {job['ciphertext'][i-1] for i, _ in job['cribs']})
        for before, after, letters in zip(job['alphabets'], alphabets, observed):
            if any(before.index(letter) != after.index(letter) for letter in letters):
                raise AssertionError('Native search moved an observed rank')
        results.append({'score': value, 'setting': job['setting'], 'alphabets': alphabets,
                        'reading': reading, 'seed': job['seed']})
    return results
