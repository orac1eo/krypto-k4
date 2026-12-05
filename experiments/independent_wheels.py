"""Test geared-wheel constraints with independent plaintext and ciphertext alphabets."""

from collections import Counter

from periods import DEFAULT_INPUT, read_cribs


def components_for(ciphertext, cribs):
    graph = {}
    for position, letter in cribs:
        left, right = (0, letter), (1, ciphertext[position - 1])
        graph.setdefault(left, []).append((right, position - 1, 1))
        graph.setdefault(right, []).append((left, position - 1, -1))
    return graph


def symbolic(graph, q, offset):
    """Express each vertex rank as A*a+B*b plus a component translation."""
    assigned = {}
    components = []
    cycles = []
    for root in graph:
        if root in assigned:
            continue
        assigned[root] = (0, 0)
        component = {root: (0, 0)}
        stack = [root]
        while stack:
            vertex = stack.pop()
            x, y = assigned[vertex]
            for other, i, direction in graph[vertex]:
                value = ((x + direction * i) % 26,
                         (y + direction * ((i + offset) // q)) % 26)
                if other in assigned:
                    old = assigned[other]
                    cycles.append(((value[0] - old[0]) % 26, (value[1] - old[1]) % 26))
                else:
                    assigned[other] = value
                    component[other] = value
                    stack.append(other)
        components.append(component)
    return components, set(cycles)


def rank_components(components, a, b):
    result = []
    for component in components:
        ranks = {vertex: (x * a + y * b) % 26 for vertex, (x, y) in component.items()}
        for side in (0, 1):
            values = [rank for (domain, _), rank in ranks.items() if domain == side]
            if len(values) != len(set(values)):
                return None
        result.append(ranks)
    return result


def scan(ciphertext, cribs, maximum_period=97):
    graph = components_for(ciphertext, cribs)
    counts = Counter()
    survivors = []
    for q in range(1, maximum_period + 1):
        for offset in range(q):
            components, cycles = symbolic(graph, q, offset)
            for a in range(26):
                for b in range(26):
                    counts['labelled'] += 1
                    if any((x * a + y * b) % 26 for x, y in cycles):
                        continue
                    counts['cycle consistent'] += 1
                    if rank_components(components, a, b) is None:
                        continue
                    counts['injective within components'] += 1
                    survivors.append((q, offset, a, b))
    return counts, survivors


def main():
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    counts, survivors = scan(ciphertext, cribs)
    print('Constraints:', dict(counts))
    print('Surviving schedules by period:', sorted(Counter(q for q, _, _, _ in survivors).items()))
    print('Survivors require joint component packing into two bijective alphabets:', len(survivors))


if __name__ == '__main__':
    main()
