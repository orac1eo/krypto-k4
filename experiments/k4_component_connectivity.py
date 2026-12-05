"""Measure exact placement connectivity for the ten saved component-search settings."""

import argparse
import json
from pathlib import Path

from component_connectivity import analyze, ranked_components
from independent_wheels import components_for
from periods import DEFAULT_INPUT, read_cribs
from two_carry_wheels import complete_alphabets, model


SAVED = Path(__file__).resolve().parents[1] / 'data' / 'two-carry-component-search.json'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--limit', type=int, default=10)
    args = parser.parse_args()
    if not 1 <= args.limit <= 10:
        parser.error('limit must be between one and ten')
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    graph = components_for(ciphertext, cribs)
    saved = json.loads(SAVED.read_text())['top']
    for index, result in enumerate(saved[:args.limit], 1):
        setting = result['setting']
        components, _ = model(graph, *setting[:2])
        ranked = ranked_components(components, setting[2:])
        first = complete_alphabets(components, setting[2:])
        report = analyze(ranked, first, result['alphabets'])
        report['saved_distance'] = report.pop('truth_distance')
        report['saved'] = report.pop('truth')
        print(json.dumps({'rank': index, 'setting': setting, **report}), flush=True)


if __name__ == '__main__':
    main()
