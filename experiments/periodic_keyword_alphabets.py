"""Join independent keyword alphabets under unrestricted periodic shifts."""

import argparse
from collections import defaultdict
from hashlib import sha256
from heapq import heappush, heapreplace
from itertools import product
import json
from pathlib import Path
from time import perf_counter

from english_model import DATA
from fourgram_model import score
from keyword_wheels import catalogue
from periods import DEFAULT_INPUT, read_cribs
from substitution import first_conflict


EXPANSION_LIMIT = 1_000_000


def phase_pairs(cribs, period):
    representatives = {}
    comparisons = []
    for j, (position, _) in enumerate(cribs):
        phase = (position - 1) % period
        if phase in representatives:
            comparisons.append((representatives[phase], j))
        else:
            representatives[phase] = j
    return comparisons, sorted(set(range(period)) - set(representatives))


def observed_ranks(ciphertext, cribs, alphabets):
    plain, cipher = [], []
    for alphabet in alphabets:
        rank = {letter: index for index, letter in enumerate(alphabet)}
        plain.append(bytes(rank[letter] for _, letter in cribs))
        cipher.append(bytes(rank[ciphertext[position - 1]] for position, _ in cribs))
    return plain, cipher


def signature_index(observations, comparisons):
    result = defaultdict(list)
    for index, ranks in enumerate(observations):
        signature = bytes((ranks[j] - ranks[i]) % 26 for i, j in comparisons)
        result[signature].append(index)
    return result


def join_groups(ciphertext, cribs, alphabets, period, ranks=None):
    known = [(position, letter, ciphertext[position - 1]) for position, letter in cribs]
    conflict = first_conflict(known, period)
    comparisons, free = phase_pairs(cribs, period)
    if conflict:
        return {'period': period, 'comparisons': len(comparisons), 'free_slots': free,
                'permutation_conflict': conflict, 'groups': []}, []
    plain, cipher = ranks if ranks is not None else observed_ranks(ciphertext, cribs, alphabets)
    left = signature_index(plain, comparisons)
    right = signature_index(cipher, comparisons)
    groups, members = [], []
    for signature in sorted(left.keys() & right.keys()):
        a, b = left[signature], right[signature]
        encoded = json.dumps([a, b], separators=(',', ':')).encode('ascii')
        groups.append({'signature': list(signature), 'plaintext_alphabets': len(a),
                       'ciphertext_alphabets': len(b), 'alphabet_pairs': len(a) * len(b),
                       'first_plaintext_id': a[0], 'first_ciphertext_id': b[0],
                       'membership_sha256': sha256(encoded).hexdigest()})
        members.append((a, b))
    return {'period': period, 'comparisons': len(comparisons), 'free_slots': free,
            'permutation_conflict': None, 'plain_signatures': len(left),
            'cipher_signatures': len(right), 'groups': groups}, members


def recover(ciphertext, cribs, plain, cipher, period, offsets=None):
    key = [None] * period
    for position, letter in cribs:
        phase = (position - 1) % period
        value = (cipher.index(ciphertext[position - 1]) - plain.index(letter)) % 26
        if key[phase] not in (None, value):
            raise ValueError('Alphabet pair does not admit this periodic key')
        key[phase] = value
    mask = ''.join('?' if key[i % period] is None else plain[(cipher.index(c) - key[i % period]) % 26]
                   for i, c in enumerate(ciphertext))
    free = [i for i, value in enumerate(key) if value is None]
    values = [0] * len(free) if offsets is None else list(offsets)
    if len(values) != len(free):
        raise ValueError('Wrong number of free key values')
    complete = key.copy()
    for i, value in zip(free, values):
        if value not in range(26):
            raise ValueError('Key values must be modulo 26')
        complete[i] = value
    reading = ''.join(plain[(cipher.index(c) - complete[i % period]) % 26]
                      for i, c in enumerate(ciphertext))
    encoded = ''.join(cipher[(plain.index(c) + complete[i % period]) % 26]
                      for i, c in enumerate(reading))
    if encoded != ciphertext or any(reading[i - 1] != c for i, c in cribs):
        raise AssertionError('Periodic-key witness fails full verification')
    return {'key_mask': key, 'forced_mask': mask, 'complete_key': complete, 'reading': reading}


def expand(ciphertext, cribs, alphabets, selected, memberships, limit=EXPANSION_LIMIT):
    total = sum(row['alphabet_pairs'] * 26**len(row['free_slots']) for row in selected)
    if total > limit:
        return {'eligible_completions': total, 'limit': limit, 'enumerated': 0,
                'status': 'budget exceeded; no completions enumerated', 'top100': []}
    known = {position - 1 for position, _ in cribs}
    heap, transcript = [], sha256()
    count = 0
    for row in selected:
        period = row['period']
        for left, right in memberships[period]:
            for plain_id, cipher_id in product(left, right):
                for assignment, offsets in enumerate(product(range(26), repeat=len(row['free_slots']))):
                    recovered = recover(ciphertext, cribs, alphabets[plain_id], alphabets[cipher_id], period, offsets)
                    value = score(recovered['reading'], known)
                    record = {'period': period, 'plaintext_id': plain_id, 'ciphertext_id': cipher_id,
                              'assignment': assignment, 'score': value, **recovered}
                    transcript.update((json.dumps(record, separators=(',', ':')) + '\n').encode('ascii'))
                    rank = (value, -period, -plain_id, -cipher_id, -assignment)
                    if len(heap) < 100:
                        heappush(heap, (rank, record))
                    elif rank > heap[0][0]:
                        heapreplace(heap, (rank, record))
                    count += 1
    if count != total:
        raise AssertionError('Completion count differs from the exact census')
    return {'eligible_completions': total, 'limit': limit, 'enumerated': count,
            'status': 'complete', 'outcome_sha256': transcript.hexdigest(),
            'top100': [record for _, record in sorted(heap, reverse=True)]}


def run():
    started = perf_counter()
    vocabulary = DATA / 'english-words.json'
    words = json.loads(vocabulary.read_text())['counts']
    entries = catalogue(words)
    alphabets = list(entries)
    if any(alphabet[::-1] not in entries for alphabet in alphabets):
        raise AssertionError('Catalogue is not closed under reversal')
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    ranks = observed_ranks(ciphertext, cribs, alphabets)
    periods, memberships = [], {}
    for period in range(1, 27):
        row, members = join_groups(ciphertext, cribs, alphabets, period, ranks)
        row['alphabet_pairs'] = sum(group['alphabet_pairs'] for group in row['groups'])
        row['labelled_completions'] = row['alphabet_pairs'] * 26**len(row['free_slots'])
        if members:
            plain_id, cipher_id = members[0][0][0], members[0][1][0]
            row['sample_witness'] = {'plaintext_id': plain_id, 'ciphertext_id': cipher_id,
                                     'plain_alphabet': alphabets[plain_id], 'cipher_alphabet': alphabets[cipher_id],
                                     **recover(ciphertext, cribs, alphabets[plain_id], alphabets[cipher_id], period)}
        periods.append(row)
        if period <= 18:
            memberships[period] = members
        print('Period', period, 'groups', len(members), 'pairs', row['alphabet_pairs'],
              'free slots', len(row['free_slots']), flush=True)
    census_seconds = perf_counter() - started
    completion = expand(ciphertext, cribs, alphabets, [row for row in periods if row['period'] <= 18], memberships)
    for record in completion['top100']:
        record['plain_alphabet'] = alphabets[record['plaintext_id']]
        record['cipher_alphabet'] = alphabets[record['ciphertext_id']]
    return {'reference_sha256': sha256(DEFAULT_INPUT.read_bytes()).hexdigest(),
            'vocabulary_sha256': sha256(vocabulary.read_bytes()).hexdigest(),
            'model_counts_sha256': sha256((DATA / 'english-fourgrams.txt').read_bytes()).hexdigest(),
            'census_sha256': sha256((''.join(json.dumps(row, sort_keys=True, separators=(',', ':')) + '\n'
                                           for row in periods)).encode('ascii')).hexdigest(),
            'catalogue_sha256': sha256(('\n'.join(alphabets) + '\n').encode('ascii')).hexdigest(),
            'catalogue_size': len(alphabets), 'catalogue_order': 'keyword_wheels.catalogue insertion order',
            'logical_period_alphabet_pair_labels': 26 * len(alphabets)**2,
            'periods': periods, 'completion': completion,
            'census_seconds': census_seconds, 'seconds': perf_counter() - started}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({key: value for key, value in result.items() if key not in ('periods', 'completion')}, indent=2))
    print('Completion:', {key: value for key, value in result['completion'].items() if key != 'top100'})
