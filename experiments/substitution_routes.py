"""Measure the best possible single-alphabet substitution for each reading route."""

from collections import Counter, defaultdict
from math import gcd

from periods import DEFAULT_INPUT, read_cribs
from route_transfer import two_turn_route


def maximum_matches(pairs):
    """Maximum weight of a one-to-one letter assignment on the observed pairs."""
    votes = defaultdict(Counter)
    for plain, cipher in pairs:
        votes[plain][cipher] += 1
    rows = sorted(votes.values(), key=len)
    remaining = [0] * (len(rows) + 1)
    for i in reversed(range(len(rows))):
        remaining[i] = remaining[i + 1] + max(rows[i].values())
    options = [row.most_common() for row in rows]
    best = 0

    def visit(i, used, score):
        nonlocal best
        if score + remaining[i] <= best:
            return
        if i == len(options):
            best = score
            return
        for cipher, count in options[i]:
            if cipher not in used:
                used.add(cipher)
                visit(i + 1, used, score + count)
                used.remove(cipher)
        # A row can be left unassigned to earn more matches on later rows.
        visit(i + 1, used, score)

    visit(0, set(), 0)
    return best


def report(text, cribs, routes):
    """Each route maps zero-based plaintext indices to ciphertext indices."""
    distances = Counter()
    closest = []
    best = len(cribs) + 1
    for name, destination in routes:
        pairs = [(plain, text[destination[i - 1]]) for i, plain in cribs]
        distance = len(pairs) - maximum_matches(pairs)
        distances[distance] += 1
        if distance < best:
            best = distance
            closest.clear()
        if distance == best:
            closest.append(name)
    print("Minimum exceptions:", best)
    print("Closest routes:", ", ".join(closest))
    print("Exceptions: route count:", dict(sorted(distances.items())))


def worksheet_routes(n):
    for a in range(1, n + 1):
        if gcd(a, n + 1) == 1:
            yield f"multiplier {a}", [(a * j) % (n + 1) - 1 for j in range(1, n + 1)]
    for widths in ((42, 14), (14, 42)):
        sources = two_turn_route(n, *widths)
        destination = [0] * n
        for j, i in enumerate(sources):
            destination[i] = j
        yield f"widths {widths}", destination


def affine_routes(n):
    for stride in range(1, n):
        if gcd(stride, n) == 1:
            for offset in range(n):
                yield f"(offset {offset}, stride {stride})", [
                    (offset + stride * i) % n for i in range(n)
                ]


def main():
    text, cribs = read_cribs(DEFAULT_INPUT)
    print("Anchored modulo 98 and ragged worksheets")
    report(text, cribs, worksheet_routes(len(text)))
    print("All affine routes modulo 97")
    report(text, cribs, affine_routes(len(text)))


if __name__ == "__main__":
    main()
