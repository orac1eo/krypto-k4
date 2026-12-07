"""Screen every legal placement within selected schedules, then refine finalists."""

import json

from component_connectivity import alphabets_for, legal_placements, ranked_components
from independent_wheels import components_for
from periods import DEFAULT_INPUT, read_cribs
from two_carry_search import optimize
from two_carry_wheels import model
from english_model import DATA


def screen(ciphertext, cribs, settings, seed_base=22013, proposals=400):
    graph = components_for(ciphertext, cribs)
    results = []
    counts = []
    for schedule_index, setting in enumerate(settings):
        components, _ = model(graph, *setting[:2])
        ranked = ranked_components(components, setting[2:])
        states = sorted(legal_placements(ranked))
        counts.append(len(states))
        for placement_index, state in enumerate(states):
            alphabets = alphabets_for(ranked, state)
            seed = seed_base + schedule_index * 100000 + placement_index
            result = optimize(ciphertext, cribs, setting, alphabets, seed=seed,
                              restarts=1, proposals=proposals, order=4)
            result.update({'placement': state, 'schedule_index': schedule_index,
                           'placement_index': placement_index, 'screen_seed': seed})
            results.append(result)
    return results, counts


def refine(ciphertext, cribs, screened, keep=16, seed_base=22013000, restarts=3, proposals=10000):
    finalists = sorted(screened, key=lambda row: row['score'], reverse=True)[:keep]
    results = []
    for index, row in enumerate(finalists):
        seed = seed_base + index
        result = optimize(ciphertext, cribs, row['setting'], row['alphabets'], seed=seed,
                          restarts=restarts, proposals=proposals, order=4, warm_start=True)
        if result['score'] < row['score']:
            raise AssertionError('Warm refinement lost the screened candidate')
        result.update({key: row[key] for key in ('placement', 'schedule_index', 'placement_index', 'screen_seed')})
        result.update({'screen_score': row['score'], 'refine_seed': seed})
        results.append(result)
    return sorted(results, key=lambda row: row['score'], reverse=True)


def main():
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    source = json.loads((DATA / 'two-carry-component-search.json').read_text())
    settings = [tuple(row['setting']) for row in source['top']]
    screened, counts = screen(ciphertext, cribs, settings)
    refined = refine(ciphertext, cribs, screened)
    print(json.dumps({'schedule_source': 'data/two-carry-component-search.json',
                      'score_order': 4, 'settings': settings, 'legal_placements': counts,
                      'screen': {'seed_base': 22013, 'restarts': 1, 'proposals': 400},
                      'refine': {'seed_base': 22013000, 'finalists': 16, 'restarts': 3,
                                 'proposals': 10000, 'warm_first_restart': True},
                      'top': refined[:10]}, indent=2))


if __name__ == '__main__':
    main()
