"""Refine the saved K4 character and lexical finalists under word likelihood."""

import hashlib
import json
import sys

from english_model import DATA
from fourgram_model import score as fourgram_score
from lexical_model import trained_model
from lexical_refinement import refine
from periods import DEFAULT_INPUT, read_cribs
from two_carry_controls import encode


SOURCE = DATA / 'native-k4-search.json'


def run():
    source = json.loads(SOURCE.read_text())
    parents = {}
    for group in ('top_fourgram', 'top_lexical'):
        for rank, candidate in enumerate(source[group], 1):
            text = candidate['reading']
            if text not in parents:
                parents[text] = {'candidate': candidate, 'selected_by': []}
            parents[text]['selected_by'].append({'ranking': group, 'rank': rank})
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    lexical = trained_model()
    known = {i-1 for i, _ in cribs}
    results = []
    for index, parent in enumerate(parents.values()):
        candidate = parent['candidate']
        initial = lexical.score(candidate['reading'])
        if initial != candidate['lexical_score']:
            raise AssertionError('Stored parent score differs from the fixed lexical model')
        result = refine(ciphertext, cribs, candidate['setting'], candidate['alphabets'], lexical, max_steps=20)
        if encode(result['reading'], result['alphabets'], candidate['setting']) != ciphertext:
            raise AssertionError('Refined keys fail independent ciphertext verification')
        if any(result['reading'][i-1] != p for i, p in cribs) or lexical.score(result['reading']) != result['lexical_score']:
            raise AssertionError('Refined reading or score failed verification')
        result.update({'parent_index': index, 'setting': candidate['setting'],
                       'selected_by': parent['selected_by'], 'initial_reading': candidate['reading'],
                       'initial_alphabets': candidate['alphabets'], 'initial_lexical_score': initial,
                       'lexical_improvement': result['lexical_score'] - initial,
                       'fourgram_score': fourgram_score(result['reading'], known)})
        results.append(result)
        print(json.dumps({'completed': index+1, 'parents': len(parents),
                          'score': result['lexical_score'], 'steps': result['accepted_steps']}), file=sys.stderr, flush=True)
    results.sort(key=lambda row: row['lexical_score'], reverse=True)
    return {'source': 'data/native-k4-search.json', 'source_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            'lexical_model': 'data/english-words.json', 'max_steps': 20, 'parent_readings': len(parents),
            'selection': 'union of the two saved top-twenty lists, deduplicated by reading, fourgram list first',
            'move': 'strictly improving best legal single swap of unused alphabet letters',
            'max_lexical_improvement': max(row['lexical_improvement'] for row in results),
            'distinct_endpoints': len({row['reading'] for row in results}),
            'local_optima': sum(row['stop'] == 'local optimum' for row in results),
            'endpoints': results}


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))
