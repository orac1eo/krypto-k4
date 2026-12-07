"""Admissible fourgram-bound pilot for period-26 keyword alphabet pairs."""

import argparse
from hashlib import sha256
from itertools import islice, product
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory, gettempdir
from time import perf_counter

from english_model import DATA
from fourgram_model import fourgram_table, score
from keyword_wheels import catalogue
from periodic_keyword_alphabets import join_groups, recover
from periods import DEFAULT_INPUT, read_cribs

SOURCE = Path(__file__).with_suffix('.cpp')
CENSUS = DATA / 'periodic-keyword-alphabets.json'
PILOT_PAIRS = 100000


def executable():
    target = Path(gettempdir()) / ('k4-period26-bound-' + sha256(SOURCE.read_bytes()).hexdigest()[:20])
    if not target.exists():
        with TemporaryDirectory(prefix='k4-period26-bound-') as directory:
            temporary = Path(directory) / 'engine'
            subprocess.run(['g++', '-O3', '-std=c++17', str(SOURCE), '-o', str(temporary)], check=True)
            temporary.replace(target)
    return target


def source_data():
    census = json.loads(CENSUS.read_text())
    for path, key in ((DEFAULT_INPUT, 'reference_sha256'), (DATA/'english-words.json', 'vocabulary_sha256'),
                      (DATA/'english-fourgrams.txt', 'model_counts_sha256')):
        if sha256(path.read_bytes()).hexdigest() != census[key]:
            raise ValueError('Stage 54 input changed: ' + str(path))
    entries = catalogue(json.loads((DATA/'english-words.json').read_text())['counts'])
    alphabets = list(entries)
    if sha256(('\n'.join(alphabets)+'\n').encode('ascii')).hexdigest() != census['catalogue_sha256']:
        raise ValueError('Stage 54 alphabet catalogue changed')
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    row, memberships = join_groups(ciphertext, cribs, alphabets, 26)
    expected = next(item for item in census['periods'] if item['period'] == 26)
    if row['groups'] != expected['groups'] or row['free_slots'] != [8, 9, 10]:
        raise ValueError('Stage 54 group census changed')
    return ciphertext, cribs, alphabets, memberships, entries


def native(ciphertext, cribs, alphabets, memberships, limit, weights=None):
    if not 0 < limit <= PILOT_PAIRS:
        raise ValueError('This pilot is restricted to the first 100,000 pairs')
    if len(ciphertext) != 97:
        raise ValueError('The native pilot requires 97 letters')
    known = {position-1 for position, _ in cribs}
    starts = [i for i in range(94) if any(j not in known for j in range(i, i+4))]
    weights = fourgram_table() if weights is None else weights
    if len(weights) != 26**4:
        raise ValueError('Expected a complete fourgram table')
    lines = [str(limit), ' '.join(map(str, weights)), str(len(starts)), ' '.join(map(str, starts)),
             ciphertext, str(len(cribs))]
    lines += [f'{position-1} {letter}' for position, letter in cribs]
    lines += [str(len(alphabets)), *alphabets, str(len(memberships))]
    for left, right in memberships:
        lines += [f'{len(left)} {len(right)}', ' '.join(map(str, left)), ' '.join(map(str, right))]
    process = subprocess.run([str(executable())], input='\n'.join(lines)+'\n', text=True,
                             capture_output=True, check=True)
    return json.loads(process.stdout)


def verify_record(record, ciphertext, cribs, alphabets):
    plain = alphabets[record['plaintext_id']]
    cipher = alphabets[record['ciphertext_id']]
    assignment = record['assignment_index']
    if not 0 <= assignment < 26**3:
        raise AssertionError('Invalid assignment')
    offsets = [assignment//676, assignment//26 % 26, assignment % 26]
    recovered = recover(ciphertext, cribs, plain, cipher, 26, offsets)
    reading, key = recovered['reading'], recovered['complete_key']
    rebuilt = ''.join(cipher[(plain.index(letter)+key[i % 26]) % 26] for i, letter in enumerate(reading))
    if rebuilt != ciphertext or score(reading, {i-1 for i, _ in cribs}) != record['score']:
        raise AssertionError('Independent winner check failed')
    if any(reading[i-1] != letter for i, letter in cribs):
        raise AssertionError('Clue mismatch')
    return dict(record, reading=reading, key=key, plain_alphabet=plain, cipher_alphabet=cipher)


def run(limit=PILOT_PAIRS):
    began = perf_counter()
    ciphertext, cribs, alphabets, memberships, entries = source_data()
    result = native(ciphertext, cribs, alphabets, memberships, limit)
    for record in result['improvements']:
        record.update(verify_record(record, ciphertext, cribs, alphabets))
    result.update(verify_record({key: result[key] for key in
                                ('plaintext_id', 'ciphertext_id', 'assignment_index', 'score')},
                               ciphertext, cribs, alphabets))
    pair_hash = sha256()
    expected = {}
    wanted = {record['pair'] for record in result['improvements']}
    pairs = (pair for left, right in memberships for pair in product(left, right))
    for i, (left, right) in enumerate(islice(pairs, limit)):
        pair_hash.update(f'{left},{right}\n'.encode('ascii'))
        if i in wanted:
            expected[i] = (left, right)
    for record in result['improvements']:
        if expected[record['pair']] != (record['plaintext_id'], record['ciphertext_id']):
            raise AssertionError('Native traversal order mismatch')
    if result['visited'] != limit or result['pruned']+result['completed'] != limit:
        raise AssertionError('Pilot accounting mismatch')
    result.update(scope='first matching-group Cartesian labels; not a random sample',
                  full_pair_count=265330418, implicit_completions_covered=limit*26**3,
                  exact_assignments_evaluated=result['completed']*26**3,
                  pair_order_sha256=pair_hash.hexdigest(),
                  tie_order='matching group, plaintext member, ciphertext member, numeric assignment',
                  plain_keyword_recipe=entries[result['plain_alphabet']],
                  cipher_keyword_recipe=entries[result['cipher_alphabet']],
                  census_sha256=sha256(CENSUS.read_bytes()).hexdigest(),
                  native_source_sha256=sha256(SOURCE.read_bytes()).hexdigest(),
                  model_counts_sha256=sha256((DATA/'english-fourgrams.txt').read_bytes()).hexdigest(),
                  seconds=perf_counter()-began)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--limit', type=int, default=PILOT_PAIRS)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run(args.limit)
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
