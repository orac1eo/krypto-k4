"""Anneal alphabet letters and observed graph-component translations together."""

import argparse
import json
from math import exp
from random import Random

from english_model import trigram_table
from gromark_search import _scored_starts
from independent_wheels import components_for
from two_carry_wheels import complete_alphabets, model, scan
from two_carry_search import representative
from periods import DEFAULT_INPUT, read_cribs


def translate(alphabets, component, observed, offset):
    """Complete the component rank translation into two alphabet permutations."""
    result = []
    for side, alphabet in enumerate(alphabets):
        moving = {letter for domain, letter in component if domain == side}
        sources = {alphabet.index(letter) for letter in moving}
        destinations = {(rank + offset) % 26 for rank in sources}
        occupied = {alphabet.index(letter) for letter in observed[side] - moving}
        if destinations & occupied:
            return None
        mapping = {rank: (rank + offset) % 26 for rank in sources}
        # Complete each open path of the partial permutation to a cycle.
        for start in sources - destinations:
            end = mapping[start]
            while end in mapping:
                end = mapping[end]
            mapping[end] = start
        updated = list(alphabet)
        for source, destination in mapping.items():
            updated[destination] = alphabet[source]
        result.append(''.join(updated))
    return tuple(result)


def optimize(ciphertext, cribs, setting, alphabets, seed=17013, restarts=3, proposals=3000, order=3):
    if order not in (3, 4):
        raise ValueError('score order must be three or four')
    rng = Random(seed)
    q, r, a, b, d = setting
    shifts = [(a*i + b*(i//q) + d*(i//r)) % 26 for i in range(len(ciphertext))]
    graph = components_for(ciphertext, cribs)
    symbolic, _ = model(graph, q, r)
    components = [set(component) for component in symbolic]
    observed = ({p for _, p in cribs}, {ciphertext[i-1] for i, _ in cribs})
    starts = _scored_starts(len(ciphertext), {i-1 for i, _ in cribs})
    weights = trigram_table()
    if order == 4:
        from fourgram_model import fourgram_table
        known_positions = {i-1 for i, _ in cribs}
        starts = [i for i in range(len(ciphertext) - 3)
                  if any(j not in known_positions for j in range(i, i+4))]
        weights = fourgram_table()
    cipher_letters = [ord(c) - 65 for c in ciphertext]
    best = None
    proposed_moves = accepted_moves = 0

    def evaluate(rows):
        plain = [ord(c) - 65 for c in rows[0]]
        inverse = [0] * 26
        for rank, letter in enumerate(rows[1]):
            inverse[ord(letter) - 65] = rank
        reading = [plain[(inverse[c] - k) % 26] for c, k in zip(cipher_letters, shifts)]
        if order == 3:
            value = sum(weights[676*reading[i] + 26*reading[i+1] + reading[i+2]] for i in starts)
        else:
            value = sum(weights[17576*reading[i] + 676*reading[i+1] + 26*reading[i+2] + reading[i+3]]
                        for i in starts)
        return value, ''.join(chr(65+c) for c in reading)

    for restart in range(restarts):
        rows = list(alphabets)
        for side in (0, 1):
            free = [i for i, c in enumerate(rows[side]) if c not in observed[side]]
            letters = list(rows[side])
            shuffled = rng.sample([letters[i] for i in free], len(free))
            for i, value in zip(free, shuffled):
                letters[i] = value
            rows[side] = ''.join(letters)
        current, reading = evaluate(rows)
        for step in range(proposals + 1):
            if best is None or current > best['score']:
                best = {'score': current, 'setting': setting, 'alphabets': list(rows), 'reading': reading}
            if step == proposals:
                break
            component_move = rng.random() < 0.3
            if component_move:
                proposed_moves += 1
                candidate = translate(rows, rng.choice(components), observed, rng.randrange(1, 26))
                if candidate is None:
                    continue
            else:
                side = rng.randrange(2)
                free = [i for i, c in enumerate(rows[side]) if c not in observed[side]]
                if len(free) < 2:
                    continue
                i, j = rng.sample(free, 2)
                candidate = list(rows)
                letters = list(candidate[side])
                letters[i], letters[j] = letters[j], letters[i]
                candidate[side] = ''.join(letters)
            score, text = evaluate(candidate)
            delta = score - current
            temperature = 3000 * (0.02 ** (step / proposals))
            if delta >= 0 or rng.random() < exp(delta / temperature):
                rows, current, reading = list(candidate), score, text
                accepted_moves += component_move
    plain, cipher = best['alphabets']
    encrypted = ''.join(cipher[(plain.index(p) + k) % 26] for p, k in zip(best['reading'], shifts))
    if encrypted != ciphertext or any(best['reading'][i-1] != p for i, p in cribs):
        raise AssertionError('Search violated the ciphertext or public plaintext')
    best['component_proposals'] = proposed_moves
    best['component_acceptances'] = accepted_moves
    return best


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--restarts', type=int, default=3)
    parser.add_argument('--proposals', type=int, default=3000)
    parser.add_argument('--order', type=int, choices=(3, 4), default=3)
    args = parser.parse_args()
    if args.restarts < 1 or args.proposals < 1:
        parser.error('search budgets must be positive')
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    _, settings = scan(ciphertext, cribs)
    representatives = sorted({representative(setting) for setting in settings})
    graph = components_for(ciphertext, cribs)
    results = []
    for index, setting in enumerate(representatives):
        components, _ = model(graph, setting[0], setting[1])
        alphabets = complete_alphabets(components, setting[2:])
        if alphabets is None:
            raise AssertionError('Unit scaling lost a feasible alphabet pair')
        results.append(optimize(ciphertext, cribs, setting, alphabets, 16013 + index,
                                args.restarts, args.proposals, args.order))
    print(json.dumps({'labelled_schedules': len(settings), 'unit_orbits': len(representatives),
                      'seed_base': 16013, 'score_order': args.order, 'restarts': args.restarts, 'proposals': args.proposals,
                      'top': sorted(results, key=lambda row: row['score'], reverse=True)[:10]}, indent=2))


if __name__ == '__main__':
    main()
