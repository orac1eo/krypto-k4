"""Compare disclosed and first-feasible crib ranks on four planted wheel ciphers."""

from random import Random
from string import ascii_uppercase

from english_model import heldout_windows
from independent_wheels import components_for
from periods import DEFAULT_INPUT, read_cribs
from two_carry_search import optimize
from two_carry_wheels import complete_alphabets, model


def encode(text, alphabets, setting):
    plain, cipher = alphabets
    q, r, a, b, d = setting
    state = 0
    output = []
    for i, p in enumerate(text):
        if i:
            state += a + (b if i % q == 0 else 0) + (d if i % r == 0 else 0)
        output.append(cipher[(plain.index(p) + state) % 26])
    return ''.join(output)


def benchmark():
    _, public = read_cribs(DEFAULT_INPUT)
    rows = []
    for trial, truth in enumerate(list(heldout_windows().values())[:4]):
        rng = Random(160130 + trial)
        true_alphabets = tuple(''.join(rng.sample(ascii_uppercase, 26)) for _ in range(2))
        setting = 3 + trial, 7 + trial, 5, 7, 9
        ciphertext = encode(truth, true_alphabets, setting)
        cribs = [(i, truth[i-1]) for i, _ in public]
        components, _ = model(components_for(ciphertext, cribs), *setting[:2])
        first = complete_alphabets(components, setting[2:])
        for arm, alphabets in [('true crib ranks', true_alphabets), ('first packing', first)]:
            result = optimize(ciphertext, cribs, setting, alphabets, seed=160130 + trial)
            assert encode(result['reading'], result['alphabets'], setting) == ciphertext
            hidden = sum(a == b for i, (a, b) in enumerate(zip(truth, result['reading']), 1)
                         if i not in dict(cribs))
            rows.append((trial, arm, result['reading'] == truth, hidden, result['score']))
    return rows


if __name__ == '__main__':
    for row in benchmark():
        print(*row)
