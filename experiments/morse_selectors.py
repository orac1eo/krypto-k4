"""Test three substitution tables selected by a Morse dot, dash or silence."""

import argparse
import hashlib
import json
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from random import Random
from string import ascii_uppercase
from zipfile import ZipFile

from english_model import ARCHIVE_SHA256, HELD_OUT, archive_letters
from k3 import column_route
from morse_pulses import seam_rows, signal
from periods import DEFAULT_INPUT, read_cribs


LETTERS = (".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- "
           ".--. --.- .-. ... - ..- ...- .-- -..- -.-- --..").split()
STATES = ".-_"
ENCODED = {letter: signal([group]) for letter, group in zip(ascii_uppercase, LETTERS)}


class MorseText:
    """Each node is a remaining suffix of one timed letter and its gap."""

    def __init__(self, groups, gaps=(3, 7)):
        words = {signal([g]) + "_" * gap for g in groups for gap in gaps}
        self.nodes = {word[i:] for word in words for i in range(len(word))}
        self.edges = {suffix: words if len(suffix) == 1 else {suffix[1:]} for suffix in self.nodes}

    def step(self, nodes, state=None):
        return {nxt for node in nodes if state is None or node[0] == state
                for nxt in self.edges[node]}

    def windows(self, length):
        windows = {"": self.nodes}
        for _ in range(length):
            following = {}
            for prefix, nodes in windows.items():
                for state in STATES:
                    reached = self.step(nodes, state)
                    if reached:
                        following[prefix + state] = reached
            windows = following
        return windows

    def domains(self, tape):
        """Which symbols at each site occur on a complete walk through the tape?"""
        forward = [self.nodes]
        for state in tape:
            reached = self.step(forward[-1], state)
            if not reached:
                return None
            forward.append(reached)
        after = forward[-1]
        possible = []
        for state, before in reversed(list(zip(tape, forward))):
            after = {node for node in before if state in (None, node[0]) and self.edges[node] & after}
            possible.append({node[0] for node in after})
        return possible[::-1]


def conflict_edges(rows):
    return [(i, j) for (i, (p, c)), (j, (q, d)) in combinations(enumerate(rows), 2)
            if (p == q) != (c == d)]


def fits(pattern, edges):
    return all(pattern[i] != pattern[j] for i, j in edges)


def grammar_fits(grammar, ciphertext, cribs):
    split, = [j for j in range(1, len(cribs)) if cribs[j][0] > cribs[j - 1][0] + 1]
    left = [(p, ciphertext[i - 1]) for i, p in cribs[:split]]
    right = [(p, ciphertext[i - 1]) for i, p in cribs[split:]]
    edges = conflict_edges(left + right)
    left_edges, right_edges = conflict_edges(left), conflict_edges(right)
    first = [p for p in grammar.windows(len(left)) if fits(p, left_edges)]
    second = [p for p in grammar.windows(len(right)) if fits(p, right_edges)]
    keys = []
    for a in first:
        for b in second:
            if not fits(a + b, edges):
                continue
            tape = [None] * len(ciphertext)
            for (i, _), state in zip(cribs, a + b):
                tape[i - 1] = state
            domains = grammar.domains(tape)
            if domains:
                keys.append((a, b, domains))
    return first, second, keys


def plaintext_domains(ciphertext, cribs, keys):
    """Take the union over compatible Morse texts and complete permutations."""
    possible = [set() for _ in ciphertext]
    for first, second, states in keys:
        inverse = {s: {} for s in STATES}
        for (i, p), state in zip(cribs, first + second):
            inverse[state][ciphertext[i - 1]] = p
        unused = {s: set(ascii_uppercase) - set(table.values()) for s, table in inverse.items()}
        for i, (c, choices) in enumerate(zip(ciphertext, states)):
            for s in choices:
                possible[i].update(inverse[s].get(c, unused[s]))
    return possible


def strip_placements(fragments, cribs, word_gaps=False):
    for fragment in fragments:
        groups = fragment["groups"]
        choices = product((3, 7), repeat=len(groups) - 1) if word_gaps else (None,)
        for gaps in choices:
            forward = signal(groups, gaps)
            for direction, tape in (("forward", forward), ("reverse", forward[::-1])):
                for start in range(len(tape) - 52):
                    pattern = "".join(tape[start + i - 22] for i, _ in cribs)
                    # Unit 'start' corresponds to position 22.
                    full = start >= 21 and start + 76 <= len(tape)
                    yield fragment["id"], direction, start, full, pattern


def strip_counts(fragments, ciphertext, cribs, word_gaps=False, report=False):
    rows = [(p, ciphertext[i - 1]) for i, p in cribs]
    train = conflict_edges(rows[:13])
    joint = conflict_edges(rows)
    counts = Counter()
    for name, direction, offset, full, pattern in strip_placements(fragments, cribs, word_gaps):
        train_ok = fits(pattern, train)
        both_ok = train_ok and fits(pattern, joint)
        for scope in ("crib spans", "full message") if full else ("crib spans",):
            counts[scope, "placements"] += 1
            counts[scope, "first"] += train_ok
            counts[scope, "both"] += both_ok
        if train_ok and report:
            inverse = {(s, c): p for s, (p, c) in zip(pattern, rows[:13])}
            predictions = [(i, inverse[s, ciphertext[i - 1]]) for (i, _), s in zip(cribs[13:], pattern[13:])
                           if (s, ciphertext[i - 1]) in inverse]
            print("Training fit and withheld predictions:", name, direction, offset, predictions)
    return counts


def completed_windows(source, patterns):
    """Match the two trained state strings 42 units apart, including full K4."""
    for direction, tape in (("forward", source), ("reverse", source[::-1])):
        for first, second in sorted(patterns):
            start = tape.find(first, 21)
            while start >= 0 and start + 76 <= len(tape):
                if tape.startswith(second, start + 42):
                    yield direction, start - 21, tape[start - 21:start + 76]
                start = tape.find(first, start + 1)


def k3_counts(plaintext, routes, patterns, ciphertext, cribs):
    hits = []
    for name, route in routes:
        source = "___".join(ENCODED[plaintext[i]] for i in route)
        for direction, offset, window in completed_windows(source, patterns):
            inverse = {(window[i - 1], ciphertext[i - 1]): p for i, p in cribs}
            reading = "".join(inverse.get(pair, "?") for pair in zip(window, ciphertext))
            hits.append((name, direction, offset, reading))
    return hits


def literary_sources(path, size, routes, patterns, ciphertext, cribs):
    """Give disjoint passages the same three layouts and two reading directions."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("Unexpected Gutenberg archive SHA-256")
    with ZipFile(path) as archive:
        for work in HELD_OUT:
            book = archive_letters(archive, work).decode("ascii")
            blocks = [book[i:i + size] for i in range(0, len(book) - size + 1, size)]
            first = any_layout = 0
            for block in blocks:
                hits = k3_counts(block, routes, patterns, ciphertext, cribs)
                first += any(name == "plaintext" for name, _, _, _ in hits)
                any_layout += bool(hits)
            yield work, len(blocks), first, any_layout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shuffles", type=int, default=0)
    parser.add_argument("--corpus", type=Path, help="pinned Gutenberg archive for natural source controls")
    args = parser.parse_args()
    if args.shuffles < 0:
        parser.error("--shuffles must be nonnegative")
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    keys = []
    for name, groups in (("forward", LETTERS), ("reverse", [g[::-1] for g in LETTERS])):
        left, right, joint = grammar_fits(MorseText(groups), ciphertext, cribs)
        print(name, "A-Z Morse, training, validation and joined patterns:", len(left), len(right), len(joint))
        keys.extend(joint)
    patterns = {(a, b) for a, b, _ in keys}
    for a, b in sorted(patterns):
        print(" ", a, b)
    domains = plaintext_domains(ciphertext, cribs, keys)
    known = dict(cribs)
    print("Hidden sites with at most three possible plaintext letters:",
          [(i, "".join(sorted(domain))) for i, domain in enumerate(domains, 1)
           if i not in known and len(domain) <= 3])
    fragments = json.loads(DEFAULT_INPUT.with_name("morse.json").read_text())["fragments"]
    for label, word_gaps in (("letter gaps", False), ("letter or word gaps", True)):
        counts = strip_counts(fragments, ciphertext, cribs, word_gaps, report=not word_gaps)
        for scope in ("crib spans", "full message"):
            print(label, scope, [counts[scope, measure] for measure in ("placements", "first", "both")])
    counts = strip_counts(seam_rows(fragments), ciphertext, cribs)
    print("Two reconstructed rows, full-message placements and joint fits:",
          counts["full message", "placements"], counts["full message", "both"])
    k3 = json.loads(DEFAULT_INPUT.with_name("k3.json").read_text())
    plain = k3["plaintext"]
    first_route = column_route(len(plain), 42)
    second_route = [first_route[i] for i in column_route(len(plain), 14)]
    assert "".join(plain[i] for i in second_route) == k3["ciphertext"]
    routes = [("plaintext", range(len(plain))), ("worksheet", first_route), ("ciphertext", second_route)]
    real = k3_counts(plain, routes, patterns, ciphertext, cribs)
    print("K3 fits (direction, zero-based offset and forced letters):", real)
    if args.corpus:
        print("Literary blocks, hits in original order, hits in any layout:",
              list(literary_sources(args.corpus, len(plain), routes, patterns, ciphertext, cribs)))
    if args.shuffles:
        rng = Random(93013)
        successes = Counter()
        for _ in range(args.shuffles):
            shuffled = [dict(f, groups=rng.sample(f["groups"], len(f["groups"]))) for f in fragments]
            control = strip_counts(shuffled, ciphertext, cribs)
            for scope in ("crib spans", "full message"):
                for measure in ("first", "both"):
                    successes[scope, measure] += control[scope, measure] > 0
        print("Shuffled strip collections with at least one fit:", args.shuffles, sorted(successes.items()))
        rng = Random(93336)
        by_source = Counter()
        total = Counter()
        for _ in range(args.shuffles):
            baseline = "".join(rng.sample(plain, len(plain)))
            trials = k3_counts(baseline, routes, patterns, ciphertext, cribs)
            by_source.update({name for name, _, _, _ in trials})
            total[len(trials)] += 1
        print("K3 shuffles with a fit by source:", sorted(by_source.items()))
        print("K3 shuffles by combined number of fits:", sorted(total.items()))


if __name__ == "__main__":
    main()
