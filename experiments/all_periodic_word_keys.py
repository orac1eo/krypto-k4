"""Test frozen rotated-word keys across all declared periodic pairs and triples."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
import math
from pathlib import Path
import resource
from time import perf_counter

from english_model import DATA
from material_clue import CONVENTIONS
from periodic_key_sums import design, fit
from periodic_word_keys import kernel_basis, signature, word_catalogues
from periods import DEFAULT_INPUT, read_cribs


def projected_checks(rows, periods):
    kernels = [kernel_basis(rows, sum(periods), prime) for prime in (2, 13)]
    result, start = [], 0
    for period in periods:
        result.append(tuple(tuple(tuple(row) for row in kernel_basis(
            [vector[start:start+period] for vector in kernel], period, prime))
            for kernel, prime in zip(kernels, (2, 13))))
        start += period
    return result


def join_words(periods, positions, values, candidates):
    """Eliminate one periodic component, hash the remaining phase differences."""
    eliminated = min(range(len(periods)), key=lambda j: periods[j]) if len(periods) == 3 else max(range(2), key=lambda j: len(candidates[j]))
    other = [j for j in range(len(periods)) if j != eliminated]
    representatives, repeats = {}, []
    for i, position in enumerate(positions):
        phase = (position-1) % periods[eliminated]
        if phase in representatives:
            repeats.append((representatives[phase], i))
        else:
            representatives[phase] = i
    phases = list(representatives)
    final_index = defaultdict(list)
    for key in candidates[eliminated]:
        final_index[tuple(key[p] for p in phases)].append(key)
    witnesses, bucket_matches = [], 0

    def finish(chosen):
        residual = [value-sum(key[(position-1) % len(key)] for key in chosen.values())
                    for position, value in zip(positions, values)]
        if any((residual[i]-residual[j]) % 26 for i, j in repeats):
            return
        required = tuple(residual[i] % 26 for i in representatives.values())
        for final in final_index.get(required, ()):
            keys = [None]*len(periods)
            keys[eliminated] = final
            for j, key in chosen.items():
                keys[j] = key
            witnesses.append(tuple(keys))

    if len(other) == 1:
        for key in candidates[other[0]]:
            finish({other[0]: key})
        return witnesses, {'probes': len(candidates[other[0]]), 'projected_pair_matches': 0}
    left, right = sorted(other, key=lambda j: len(candidates[j]))
    index = defaultdict(list)
    for key in candidates[left]:
        shifts = [key[(i-1) % len(key)] for i in positions]
        index[tuple((shifts[j]-shifts[i]) % 26 for i, j in repeats)].append(key)
    target = tuple((values[j]-values[i]) % 26 for i, j in repeats)
    for key in candidates[right]:
        shifts = [key[(i-1) % len(key)] for i in positions]
        required = tuple((value-shifts[j]+shifts[i]) % 26 for value, (i, j) in zip(target, repeats))
        matches = index.get(required, ())
        bucket_matches += len(matches)
        for first in matches:
            finish({left: first, right: key})
    return witnesses, {'probes': len(candidates[right]), 'projected_pair_matches': bucket_matches}


def scan_family(ciphertext, cribs, period_sets, catalogues):
    positions = [i for i, _ in cribs]
    counts, records = Counter(), []
    for periods in period_sets:
        counts['period_sets'] += 1
        rows = design(periods, positions)
        checks = None
        indices = {}
        offsets = [sum(periods[:j]) for j in range(len(periods))]
        for convention, (plain, cipher, sign) in enumerate(CONVENTIONS):
            counts['conventions'] += 1
            values = [(cipher.index(ciphertext[i-1])+sign*plain.index(p)) % 26 for i, p in cribs]
            solutions = [fit(rows, values, prime) for prime in (2, 13)]
            if any(solution is None for solution in solutions):
                continue
            counts['joint_fitting_conventions'] += 1
            record = {'periods': periods, 'convention': convention, 'component_candidates': [None]*len(periods), 'witnesses': []}
            records.append(record)
            empty = next((j for j, period in enumerate(periods) if not catalogues[period]), None)
            if empty is not None:
                record['component_candidates'][empty] = 0
                record['rejection'] = 'empty word catalogue'
                counts['empty_catalogue_rejections'] += 1
                continue
            if checks is None:
                checks = projected_checks(rows, periods)
            binary, thirteen = [s[1] for s in solutions]
            particular = [(v+13*((u-v) % 2)) % 26 for u, v in zip(binary, thirteen)]
            order = sorted(range(len(periods)), key=lambda j: math.log(len(catalogues[periods[j]]))
                           -len(checks[j][0])*math.log(2)-len(checks[j][1])*math.log(13))
            candidates = [None]*len(periods)
            for j in order:
                if j not in indices:
                    index = defaultdict(list)
                    for key in catalogues[periods[j]]:
                        index[signature(key, checks[j])].append(key)
                    indices[j] = index
                target = signature(particular[offsets[j]:offsets[j]+periods[j]], checks[j])
                candidates[j] = indices[j].get(target, ())
                record['component_candidates'][j] = len(candidates[j])
                if not candidates[j]:
                    record['rejection'] = 'individual component projection'
                    counts['individual_projection_rejections'] += 1
                    break
            else:
                counts['cases_reaching_join'] += 1
                matches, join_counts = join_words(periods, positions, values, candidates)
                counts.update(join_counts)
                record['join'] = join_counts
                for keys in matches:
                    stream = [sum(key[i % len(key)] for key in keys) % 26 for i in range(len(ciphertext))]
                    reading = ''.join(plain[sign*(k-cipher.index(c)) % 26] for k, c in zip(stream, ciphertext))
                    encrypted = ''.join(cipher[(k-sign*plain.index(p)) % 26] for k, p in zip(stream, reading))
                    if encrypted != ciphertext or any(reading[i-1] != p for i, p in cribs):
                        raise AssertionError('Joined word keys fail independent verification')
                    record['witnesses'].append({'keys': [catalogues[len(key)][key] for key in keys], 'reading': reading})
                counts['word_key_witnesses'] += len(matches)
                record['rejection'] = None if matches else 'joint word-key constraints'
    for name in ('empty_catalogue_rejections', 'individual_projection_rejections',
                 'cases_reaching_join', 'probes', 'projected_pair_matches', 'word_key_witnesses'):
        counts.setdefault(name, 0)
    return dict(counts), records


def run():
    started = perf_counter()
    words = json.loads((DATA / 'english-words.json').read_text())['counts']
    catalogues = word_catalogues(words, range(2, 27))
    print('Catalogue keys', sum(map(len, catalogues.values())), 'peak RSS KiB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, flush=True)
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    result = {'rule_source': 'notes/periodic-word-keys.md', 'catalogue_sizes': {p: len(keys) for p, keys in catalogues.items()}, 'families': {}}
    for name, period_sets in [('pairs', combinations(range(2, 27), 2)), ('triples', combinations(range(2, 14), 3))]:
        counts, records = scan_family(ciphertext, cribs, period_sets, catalogues)
        result['families'][name] = {'counts': counts, 'cases': records}
        print(name, counts, flush=True)
    result.update(seconds=perf_counter()-started, peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print('Runtime', result['seconds'], 'peak RSS KiB', result['peak_rss_kib'], flush=True)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    result = run()
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2) + '\n')
