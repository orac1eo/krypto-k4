"""Measure component-moving recovery at two proposal budgets on planted ciphers."""

from random import Random
from string import ascii_uppercase

from english_model import heldout_windows, trigram_table
from gromark_search import _scored_starts
from independent_wheels import components_for
from periods import DEFAULT_INPUT, read_cribs
from two_carry_component_search import optimize
from two_carry_controls import encode
from two_carry_wheels import complete_alphabets, model


def benchmark():
    _, public = read_cribs(DEFAULT_INPUT)
    rows = []
    for trial, truth in enumerate(list(heldout_windows().values())[:4]):
        rng = Random(160130 + trial)
        true_alphabets = tuple(''.join(rng.sample(ascii_uppercase, 26)) for _ in range(2))
        setting = 3 + trial, 7 + trial, 5, 7, 9
        ciphertext = encode(truth, true_alphabets, setting)
        cribs = [(i, truth[i-1]) for i, _ in public]
        ranks = [ord(c) - 65 for c in truth]
        starts = _scored_starts(len(truth), {i-1 for i, _ in cribs})
        weights = trigram_table()
        truth_score = sum(weights[676*ranks[i] + 26*ranks[i+1] + ranks[i+2]] for i in starts)
        print('Truth score', trial, truth_score, flush=True)
        components, _ = model(components_for(ciphertext, cribs), *setting[:2])
        first = complete_alphabets(components, setting[2:])
        for budget in (3000, 30000):
            result = optimize(ciphertext, cribs, setting, first, seed=160130 + trial, proposals=budget)
            assert encode(result['reading'], result['alphabets'], setting) == ciphertext
            hidden = sum(a == b for i, (a, b) in enumerate(zip(truth, result['reading']), 1)
                         if i not in dict(cribs))
            row = (trial, budget, result['reading'] == truth, hidden, result['score'], result['component_acceptances'])
            rows.append(row)
            print(*row, flush=True)
    return rows


if __name__ == '__main__':
    benchmark()
