"""Test period-14 alphabets formed from a keyword followed by unused letters in order."""

from collections import Counter
from itertools import combinations, permutations
from math import factorial
from string import ascii_uppercase

from material_clue import decrypt
from periods import DEFAULT_INPUT, read_cribs


def cut_equations(rows, cut, period=14):
    """Collect rank(a) + rank(b) = rank(c) + rank(d) in each shared phase."""
    by_phase = {}
    equations = set()
    for i, p, c in rows:
        phase = (i - 1 + (cut is not None and i >= cut)) % period
        group = by_phase.setdefault(phase, [])
        for q, d in group:
            if (p == q) != (c == d) or (p == c) != (q == d):
                return None
            left, right = sorted((tuple(sorted((c, q))), tuple(sorted((p, d)))))
            if left != right:
                equations.add(left + right)
        group.append((p, c))
    return equations


def count_orders(prefix, equations, size):
    """Count all prefix orders consistent with the equations for this membership set."""
    k = len(prefix)
    rank = [0] * size
    for letter in prefix:
        rank[letter] = -1
    tail_rank = k
    for letter, value in enumerate(rank):
        if value == 0:
            rank[letter] = tail_rank
            tail_rank += 1

    frequency = Counter()
    pending = []
    for a, b, c, d in equations:
        variables = [v for v in (a, b, c, d) if rank[v] < 0]
        if variables:
            pending.append((a, b, c, d))
            frequency.update(variables)
        elif (rank[a] + rank[b] - rank[c] - rank[d]) % size:
            return 0
    order = sorted(frequency, key=frequency.get, reverse=True)
    # Check each equation as soon as its last unknown rank has been assigned.
    due = {v: [] for v in order}
    for equation in pending:
        last = max((v for v in equation if rank[v] < 0), key=order.index)
        due[last].append(equation)
    completions = factorial(k - len(order))

    def visit(depth, free):
        if depth == len(order):
            return completions
        v = order[depth]
        count = 0
        choices = free
        while choices:
            bit = choices & -choices
            choices ^= bit
            rank[v] = bit.bit_length() - 1
            if all((rank[a] + rank[b] - rank[c] - rank[d]) % size == 0
                   for a, b, c, d in due[v]):
                count += visit(depth + 1, free ^ bit)
        rank[v] = -1
        return count

    return visit(0, (1 << k) - 1)


def exhaustive_count(equations, prefix_length, size):
    return sum(count_orders(prefix, equations, size)
               for prefix in combinations(range(size), prefix_length))


def evaluate_cribs(text, cribs):
    positions = [i for i, _ in cribs]
    rows = [(i, ord(p) - 65, ord(text[i - 1]) - 65) for i, p in cribs]
    cases = {}
    for cut in [None] + positions[1:]:
        equations = cut_equations(rows, cut)
        if equations is not None:
            cases[cut] = equations
    common = sorted(set.intersection(*cases.values()))
    print("Cuts passing the elementary tests:", list(cases))
    print("Equations shared by every surviving cut:")
    for a, b, c, d in common:
        print(" ", ascii_uppercase[a] + ascii_uppercase[b],
              "=", ascii_uppercase[c] + ascii_uppercase[d])
    candidates = exhaustive_count(common, 7, 26)
    print("Seven-letter prefix alphabets satisfying all shared equations:", candidates)
    return candidates


def controls():
    # Compare the complete search against every ordered prefix on a seven-letter toy.
    equations = [(0, 0, 1, 4), (0, 6, 1, 1), (2, 4, 3, 5)]
    expected = 0
    for prefix in permutations(range(7), 3):
        alphabet = list(prefix) + sorted(set(range(7)) - set(prefix))
        rank = [alphabet.index(i) for i in range(7)]
        expected += all((rank[a] + rank[b] - rank[c] - rank[d]) % 7 == 0
                        for a, b, c, d in equations)
    assert 0 < expected < 210
    assert exhaustive_count(equations, 3, 7) == expected

    _, cribs = read_cribs(DEFAULT_INPUT)
    alphabet = "".join(dict.fromkeys("KRYPTOS" + ascii_uppercase))
    key = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[:14]
    rows = []
    for i, p in cribs:
        k = key[(i - 1 + (i >= 64)) % 14]
        c = alphabet[(alphabet.index(p) + alphabet.index(k)) % 26]
        rows.append((i, ord(p) - 65, ord(c) - 65))
    equations = cut_equations(rows, 64)
    assert equations is not None
    assert count_orders([ord(v) - 65 for v in "KRYPTOS"], sorted(equations), 26) > 0
    return expected


def parity_check(text):
    """Count minority positions in each plaintext letter's ciphertext-position parity."""
    alphabet = "TKLVMRZDPJSUFBOWIYAHGXENQC"
    scores = []
    for letter in ascii_uppercase:
        reading = decrypt(text, alphabet, "RMQJTS" + letter + "ISXVKSV", omitted_before=64)
        counts = {}
        for i, (p, c) in enumerate(zip(reading, text)):
            bit = (ord(c) - 65 + i) % 2
            counts.setdefault(p, [0, 0])[bit] += 1
        scores.append(sum(min(pair) for pair in counts.values()))
        assert reading[0] == reading[39] == "J"
    return min(scores), max(scores)


if __name__ == "__main__":
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    print("Positive and small exhaustive controls passed:", controls())
    print("Minority parity positions for 26 assignment completions:", parity_check(ciphertext))
    evaluate_cribs(ciphertext, cribs)
