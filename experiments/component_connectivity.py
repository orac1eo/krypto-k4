"""Enumerate legal observed-alphabet placements and their component-move graph."""

from collections import Counter, deque
from random import Random
from string import ascii_uppercase

from english_model import heldout_windows
from independent_wheels import components_for
from periods import DEFAULT_INPUT, read_cribs
from two_carry_controls import encode
from two_carry_wheels import complete_alphabets, model


def ranked_components(components, coefficients):
    return [{vertex: sum(a * b for a, b in zip(terms, coefficients)) % 26
             for vertex, terms in component.items()}
            for component in sorted(components, key=len, reverse=True)]


def placement(ranked, alphabets):
    offsets = []
    for component in ranked:
        values = {(alphabets[side].index(letter) - rank) % 26
                  for (side, letter), rank in component.items()}
        if len(values) != 1:
            raise ValueError('Alphabet does not realize component differences')
        offsets.append(values.pop())
    return tuple((offset - offsets[0]) % 26 for offset in offsets[1:])


def alphabets_for(ranked, state):
    """Complete a normalized observed-letter placement to two alphabet permutations."""
    if len(state) != len(ranked) - 1 or any(not 0 <= offset < 26 for offset in state):
        raise ValueError('Expected one rank offset per component after the anchor')
    rows = [[''] * 26 for _ in range(2)]
    for component, offset in zip(ranked, (0,) + tuple(state)):
        for (side, letter), rank in component.items():
            destination = (rank + offset) % 26
            if rows[side][destination]:
                raise ValueError('Observed letters collide at one alphabet rank')
            rows[side][destination] = letter
    for row in rows:
        unused = iter(letter for letter in ascii_uppercase if letter not in row)
        for rank, letter in enumerate(row):
            if not letter:
                row[rank] = next(unused)
    return tuple(''.join(row) for row in rows)


def legal_placements(ranked):
    """Fix the largest component at zero and exhaust all collision-free offsets."""
    masks = [[tuple(sum(1 << ((rank + offset) % 26)
                        for (side, _), rank in component.items() if side == domain)
                   for domain in (0, 1)) for offset in range(26)] for component in ranked]
    result = set()

    def visit(index, left, right, state):
        if index == len(masks):
            result.add(state)
            return
        for offset, (x, y) in enumerate(masks[index]):
            if not (left & x or right & y):
                visit(index + 1, left | x, right | y, state + (offset,))

    visit(1, *masks[0][0], ())
    return result


def neighbors(state, legal):
    for index in range(len(state)):
        for offset in range(26):
            if offset != state[index]:
                candidate = state[:index] + (offset,) + state[index + 1:]
                if candidate in legal:
                    yield candidate
    # Moving the anchored component by delta and restoring the gauge
    # subtracts delta from every other component offset.
    for delta in range(1, 26):
        candidate = tuple((offset - delta) % 26 for offset in state)
        if candidate in legal:
            yield candidate


def distances(start, legal):
    visited = {start: 0}
    queue = deque([start])
    while queue:
        state = queue.popleft()
        for candidate in neighbors(state, legal):
            if candidate not in visited:
                visited[candidate] = visited[state] + 1
                queue.append(candidate)
    return visited


def analyze(ranked, first, truth):
    legal = legal_placements(ranked)
    start, target = placement(ranked, first), placement(ranked, truth)
    if start not in legal or target not in legal:
        raise AssertionError('A supplied alphabet pair has an illegal placement')
    reached = distances(start, legal)
    sizes = [len(reached)]
    unseen = legal - reached.keys()
    while unseen:
        component = distances(min(unseen), legal)
        sizes.append(len(component))
        unseen.difference_update(component)
    return {'legal': len(legal), 'connected_components': len(sizes),
            'component_sizes': sorted(Counter(sizes).items()),
            'first_component': len(reached), 'truth_distance': reached.get(target),
            'first': start, 'truth': target}


def main():
    _, public = read_cribs(DEFAULT_INPUT)
    for trial, truth in enumerate(list(heldout_windows().values())[:4]):
        rng = Random(160130 + trial)
        alphabets = tuple(''.join(rng.sample(ascii_uppercase, 26)) for _ in range(2))
        setting = 3 + trial, 7 + trial, 5, 7, 9
        ciphertext = encode(truth, alphabets, setting)
        cribs = [(i, truth[i - 1]) for i, _ in public]
        components, _ = model(components_for(ciphertext, cribs), *setting[:2])
        first = complete_alphabets(components, setting[2:])
        ranked = ranked_components(components, setting[2:])
        print('Trial', trial, 'components', len(ranked), analyze(ranked, first, alphabets), flush=True)


if __name__ == '__main__':
    main()
