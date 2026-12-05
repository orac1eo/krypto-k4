"""Certify the two-wheel obstruction after normalizing its carry coefficient."""

from collections import Counter

from periods import DEFAULT_INPUT, read_cribs


def check_schedule(observations, interval, offset):
    """Propagate differences for b=1; report a cycle or injectivity conflict."""
    carry = lambda i: (i + offset) // interval
    slope = -7 * (carry(73) - carry(32)) % 26
    constant = (-32 * slope - carry(32)) % 26
    edges = {}
    for i, plain, cipher in observations:
        shift = (slope * i + carry(i) + constant) % 26
        edges.setdefault(plain, []).append((cipher, shift))
        edges.setdefault(cipher, []).append((plain, -shift))
    ranks = {observations[0][1]: 0}
    stack = list(ranks)
    while stack:
        plain = stack.pop()
        for cipher, shift in edges[plain]:
            value = (ranks[plain] + shift) % 26
            if cipher in ranks:
                if ranks[cipher] != value:
                    return 'cycle'
            else:
                ranks[cipher] = value
                stack.append(cipher)
    if len(ranks) != len(edges):
        raise AssertionError('The proof requires a connected crib graph')
    return 'collision' if len(set(ranks.values())) < len(ranks) else 'survivor'


def main():
    text, cribs = read_cribs(DEFAULT_INPUT)
    observations = [(position - 1, plain, text[position - 1]) for position, plain in cribs]
    selfmaps = {i for i, plain, cipher in observations if plain == cipher}
    if not {32, 73} <= selfmaps:
        raise AssertionError('The coefficient elimination requires both self-maps')
    letters = {letter for _, plain, cipher in observations for letter in (plain, cipher)}
    if len(letters) != 21:
        raise AssertionError('The nonunit obstruction requires the 21-letter component')
    reached = {observations[0][1]}
    for _ in letters:
        for _, plain, cipher in observations:
            if plain in reached or cipher in reached:
                reached.update((plain, cipher))
    if reached != letters:
        raise AssertionError('The 21 letters must form one connected component')
    counts = Counter(check_schedule(observations, q, offset)
                     for q in range(1, 98) for offset in range(q))
    print('Crib letters:', ''.join(sorted(letters)))
    print('Normalized schedules:', sum(counts.values()))
    print('Outcomes:', dict(counts))
    if counts['survivor']:
        raise AssertionError('A schedule survived the claimed exclusion')


if __name__ == '__main__':
    main()
