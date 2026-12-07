"""Apply the frozen mixed-alphabet construction to the full spiral catalogue."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from time import perf_counter

from interleaved_periodic_keys import PERIODS
from material_clue import CONVENTIONS
from mixed_alphabet_layers import conversions, encrypt, key_assignments, observed_rows, reading, solve_constraints
from periods import DEFAULT_INPUT, read_cribs
from spiral_periodic_keys import routes


def scan(ciphertext, cribs, catalogue):
    counts, components, root_counts, survivors = Counter(), Counter(), Counter(), []
    digest = sha256()
    for route_index, (route, label) in enumerate(catalogue.items()):
        for periods in product(PERIODS, repeat=2):
            rows_by_convention = [observed_rows(ciphertext, cribs, route, periods, convention)
                                  for convention in CONVENTIONS]
            for conversion, permutation in conversions().items():
                for index, (convention, rows) in enumerate(zip(CONVENTIONS, rows_by_convention)):
                    result = solve_constraints(rows, *periods, permutation)
                    record = {'route': label, 'periods': periods, 'conversion': conversion,
                              'convention': index, **result}
                    digest.update(json.dumps(record, sort_keys=True, separators=(',', ':')).encode()+b'\n')
                    counts['settings'] += 1
                    counts['root_probes'] += result['root_probes']
                    counts['fitting_settings'] += result['complete_key_assignments'] > 0
                    counts['complete_key_assignments'] += result['complete_key_assignments']
                    components[len(result['components'])] += 1
                    root_counts[tuple(len(c['assignments']) for c in result['components'])] += 1
                    if result['complete_key_assignments']:
                        first, second = next(key_assignments(result, rows, permutation, *periods))
                        text = reading(ciphertext, route, convention, permutation, first, second)
                        if encrypt(text, route, convention, permutation, first, second) != ciphertext or any(text[i-1] != p for i, p in cribs):
                            raise AssertionError('Survivor witness fails full verification')
                        record['first_witness'] = {'first_key': first, 'second_key': second, 'reading': text}
                        survivors.append(record)
        if (route_index+1) % 100 == 0:
            print('Routes', route_index+1, 'settings', counts['settings'], 'fits', counts['fitting_settings'], flush=True)
    return {'routes': len(catalogue), 'summary': dict(counts), 'component_count_histogram': dict(components),
            'component_solution_histogram': [{'counts': key, 'settings': value} for key, value in sorted(root_counts.items())],
            'all_cases_sha256': digest.hexdigest(), 'survivors': survivors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-results', type=Path)
    args = parser.parse_args()
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    catalogue = routes(len(ciphertext))
    started = perf_counter()
    pilot = scan(ciphertext, cribs, dict(list(catalogue.items())[:32]))
    pilot_seconds = perf_counter()-started
    print('Pilot settings', pilot['summary']['settings'], 'seconds', pilot_seconds,
          'estimated full seconds', pilot_seconds*len(catalogue)/32, flush=True)
    started = perf_counter()
    result = scan(ciphertext, cribs, catalogue)
    result['seconds'] = perf_counter()-started
    result['pilot'] = {'routes': 32, 'seconds': pilot_seconds, 'all_cases_sha256': pilot['all_cases_sha256']}
    if args.save_results:
        args.save_results.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k != 'survivors'}, indent=2), flush=True)


if __name__ == '__main__':
    main()
