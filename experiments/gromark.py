"""Test the five-digit decimal Gromark chain under fixed and free alphabets."""

from collections import Counter, defaultdict
from itertools import combinations, product
from string import ascii_uppercase

from periods import ALPHABETS, DEFAULT_INPUT, read_cribs


def chain(primer, size):
    digits = list(primer)
    for i in range(5, size):
        digits.append((digits[i - 5] + digits[i - 4]) % 10)
    return digits[:size]


def fixed_plain_map(observations, digits, alphabet, initial=None):
    """Return the partial bijection from ciphertext letters to numeric slots."""
    forward = dict(initial or {})
    inverse = {v: k for k, v in forward.items()}
    for index, plain, cipher in observations:
        slot = (alphabet.index(plain) + digits[index]) % 26
        if forward.setdefault(cipher, slot) != slot or inverse.setdefault(slot, cipher) != cipher:
            return None
    return forward


def mixed_components(equations, size=26):
    """Assign relative coordinates in the bipartite graph of the two alphabets."""
    graph = defaultdict(list)
    for plain, cipher, digit in equations:
        left, right = (0, plain), (1, cipher)
        graph[left].append((right, digit))
        graph[right].append((left, -digit))
    unseen = set(graph)
    components = []
    while unseen:
        root = min(unseen)
        stack = [root]
        values = {root: 0}
        slots = (set(), set())
        while stack:
            node = stack.pop()
            side, _ = node
            value = values[node]
            if value in slots[side]:
                return None
            slots[side].add(value)
            for other, delta in graph[node]:
                required = (value + delta) % size
                if other not in values:
                    values[other] = required
                    stack.append(other)
                elif values[other] != required:
                    return None
        unseen.difference_update(values)
        components.append(slots)
    return components


def can_pack(components, size=26):
    """Translate components until the two sets of alphabet slots are disjoint."""
    choices = []
    for left, right in sorted(components, key=lambda s: len(s[0]) + len(s[1]), reverse=True):
        rotations = []
        for delta in range(size):
            rotations.append(tuple(sum(1 << ((x + delta) % size) for x in side)
                                   for side in (left, right)))
        choices.append(rotations)
    if not choices:
        return True
    # Rotating both complete alphabets together preserves every equation.
    def place(i, used_left, used_right):
        if i == len(choices):
            return True
        for left, right in choices[i]:
            if not (left & used_left or right & used_right):
                if place(i + 1, used_left | left, used_right | right):
                    return True
        return False

    return place(1, *choices[0][0])


def letter_domains(text, observations, primers):
    """All marginal plaintext letters attainable at each position over the fitting keys."""
    known = {i for i, _, _ in observations}
    named = {p for _, p, _ in observations}
    unnamed = sorted(set(ascii_uppercase) - named)
    # Unseen plaintext labels may be permuted freely. One representative suffices.
    representatives = sorted(named) + unnamed[:1]
    domains = {i: set() for i in range(len(text)) if i not in known}
    for primer in primers:
        digits = chain(primer, len(text))
        given = [(p, c, digits[i]) for i, p, c in observations]
        for i, allowed in domains.items():
            for p in representatives:
                if p in allowed:
                    continue
                pieces = mixed_components(given + [(p, text[i], digits[i])])
                if pieces is not None and can_pack(pieces):
                    allowed.update(unnamed if p in unnamed else [p])
    return domains


def main():
    text, cribs = read_cribs(DEFAULT_INPUT)
    observed = [(i - 1, p, text[i - 1]) for i, p in cribs]
    train, test = observed[:13], observed[13:]
    # A repeated plaintext/ciphertext pair must receive the same digit.
    pairs = defaultdict(list)
    for i, p, c in observed:
        pairs[p, c].append(i)
    repeats = [(indices[0], j) for indices in pairs.values() for j in indices[1:]]
    fixed = defaultdict(Counter)
    forced_hist = defaultdict(Counter)
    relative = []
    feasible = []
    for primer in product(range(10), repeat=5):
        digits = chain(primer, len(text))
        for label, alphabet in ALPHABETS.items():
            mapping = fixed_plain_map(train, digits, alphabet)
            if mapping is None:
                continue
            fixed[label]["first span"] += 1
            forced = [(alphabet[(mapping[c] - digits[i]) % 26], p)
                      for i, p, c in test if c in mapping]
            forced_hist[label][sum(a == b for a, b in forced), len(forced)] += 1
            if fixed_plain_map(test, digits, alphabet, mapping) is not None:
                fixed[label]["both spans"] += 1
        if any(digits[i] != digits[j] for i, j in repeats):
            continue
        equations = [(p, c, digits[i]) for i, p, c in observed]
        pieces = mixed_components(equations)
        if pieces is not None:
            relative.append(primer)
            if can_pack(pieces):
                feasible.append(primer)
    for label in ALPHABETS:
        print(label, "fixed plaintext: first span", fixed[label]["first span"],
              "both spans", fixed[label]["both spans"])
        print("Held-out forced predictions (correct, attempted):", dict(sorted(forced_hist[label].items())))
    print("Two free alphabets, consistent within components:", len(relative))
    print("Two free alphabets, completed jointly:", len(feasible))
    print(" ".join("".join(map(str, p)) for p in feasible))
    domains = letter_domains(text, observed, feasible)
    streams = [chain(p, len(text)) for p in feasible]
    matching_cipher = [(i, j) for i, j in combinations(domains, 2) if text[i] == text[j]]
    distinct = [(i + 1, j + 1) for i, j in matching_cipher
                if all(d[i] != d[j] for d in streams)]
    print("Forced distinct pairs among equal ciphertext letters:", distinct)
    print("Marginal domain size: position count", dict(sorted(Counter(map(len, domains.values())).items())))
    for i, allowed in domains.items():
        if len(allowed) < 26:
            print("Position", i + 1, "excludes", "".join(sorted(set(ascii_uppercase) - allowed)))


if __name__ == "__main__":
    main()
