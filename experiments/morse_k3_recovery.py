"""Try to recover three substitution tables selected by a timed window of K3."""

import argparse
import hashlib
import json
from collections import Counter
from itertools import combinations
from math import factorial, prod
from operator import itemgetter
from pathlib import Path
from random import Random
from string import ascii_uppercase
from zipfile import ZipFile

from english_model import ARCHIVE_SHA256, HELD_OUT, archive_letters, heldout_windows, trigram_table
from gromark_search import _gain, _indices, _scored_starts
from language_controls import overlay, score
from morse_pulses import signal
from morse_selectors import LETTERS, STATES, conflict_edges, fits
from periods import DEFAULT_INPUT, read_cribs


def k3_windows(ciphertext, cribs):
    source = json.loads(DEFAULT_INPUT.with_name('k3.json').read_text())['plaintext']
    tape = signal([LETTERS[ord(p) - 65] for p in source])
    edges = conflict_edges([(p, ciphertext[i - 1]) for i, p in cribs])
    for direction, track in [('forward', tape), ('reverse', tape[::-1])]:
        for start in range(len(track) - len(ciphertext) + 1):
            window = track[start:start + len(ciphertext)]
            if fits(''.join(window[i - 1] for i, _ in cribs), edges):
                yield direction, start, window


def slots_and_anchors(ciphertext, tape, cribs):
    if len(tape) != len(ciphertext):
        raise ValueError('The schedule must cover the entire ciphertext')
    slots = [26 * STATES.index(s) + ord(c) - 65 for s, c in zip(tape, ciphertext)]
    fixed = {}
    for pos, plain in cribs:
        slot = slots[pos - 1]
        if fixed.setdefault(slot, ord(plain) - 65) != ord(plain) - 65:
            raise ValueError('A slot has two plaintext letters')
    for state in range(3):
        values = [v for k, v in fixed.items() if k // 26 == state]
        if len(set(values)) != len(values):
            raise ValueError('One state maps distinct slots to the same letter')
    return slots, fixed


def search(ciphertext, tape, cribs, budget, seed=9371):
    """Climb the trigram score by swapping two free labels in one table."""
    slots, fixed = slots_and_anchors(ciphertext, tape, cribs)
    starts = _scored_starts(len(tape), {i - 1 for i, _ in cribs})
    triples = [slots[i:i + 3] for i in starts]
    places = [{} for _ in range(78)]
    for i, triple in enumerate(triples):
        for slot, place in zip(triple, (676, 26, 1)):
            places[slot][i] = places[slot].get(i, 0) + place
    free, available, moves = [], [], []
    for base in range(0, 78, 26):
        row = [i for i in range(base, base + 26) if i not in fixed]
        assigned = {fixed[i] for i in range(base, base + 26) if i in fixed}
        labels = sorted(set(range(26)) - assigned)
        free.append(row)
        available.append(labels)
        for a, b in combinations(row, 2):
            indices = sorted(places[a].keys() | places[b].keys())
            if indices:
                effects = [(i, places[a].get(i, 0) - places[b].get(i, 0)) for i in indices]
                moves.append((a, b, effects))
    rng = Random(seed)
    weights = trigram_table()
    best = None
    remaining = budget
    while True:
        labels = [fixed.get(i, 0) for i in range(78)]
        for row, names in zip(free, available):
            for i, value in zip(row, rng.sample(names, len(names))):
                labels[i] = value
        indices = _indices(triples, labels)
        total = sum(weights[i] for i in indices)
        while remaining and moves:
            improvement = 0
            for a, b, effects in moves:
                delta = _gain(weights, indices, effects, labels[b] - labels[a])
                if delta > improvement:
                    improvement, chosen = delta, (a, b, effects)
                remaining -= 1
                if not remaining:
                    break
            if not improvement:
                break
            a, b, effects = chosen
            step = labels[b] - labels[a]
            for i, coefficient in effects:
                indices[i] += step * coefficient
            labels[a], labels[b] = labels[b], labels[a]
            total += improvement
        if best is None or total > best[0]:
            reading = ''.join(ascii_uppercase[labels[i]] for i in slots)
            tables = [''.join(ascii_uppercase[x] for x in labels[i:i + 26]) for i in range(0, 78, 26)]
            best = total, reading, tables
        if not remaining or not moves:
            break
    total, reading, tables = best
    if total != score(reading, starts, weights) or encrypt(reading, tape, tables) != ciphertext:
        raise AssertionError('A recovered reading failed independent checks')
    return best


def encrypt(reading, tape, tables):
    maps = [dict(zip(table, ascii_uppercase)) for table in tables]
    return ''.join(maps[STATES.index(s)][p] for s, p in zip(tape, reading))


def shuffle_hidden(ciphertext, tape, cribs, rng):
    hidden = set(range(len(tape))) - {i - 1 for i, _ in cribs}
    out = list(ciphertext)
    for state in STATES:
        sites = [i for i, s in enumerate(tape) if s == state and i in hidden]
        letters = rng.sample([ciphertext[j] for j in sites], len(sites))
        for i, letter in zip(sites, letters):
            out[i] = letter
    return ''.join(out)


def window_inventories(book, tape, cribs):
    """Yield the three letter inventories after inserting the cribs in each window."""
    observed = {i - 1: p for i, p in cribs}
    selectors = []
    anchors = []
    for state in STATES:
        sites = [i for i, s in enumerate(tape) if s == state and i not in observed]
        selectors.append(itemgetter(*sites) if sites else lambda _: ())
        anchors.append(frozenset(p for i, p in observed.items() if tape[i] == state))
    for i in range(len(book) - len(tape) + 1):
        window = book[i:i + len(tape)]
        yield tuple(len(anchor.union(get(window))) for anchor, get in zip(anchors, selectors))


def inventory_counts(book, tape, cribs, target):
    """Count independently anchored English windows with as much state-wise diversity."""
    target = tuple(target)
    results = Counter()
    for counts in window_inventories(book, tape, cribs):
        results['windows'] += 1
        results['sum at least K4'] += sum(counts) >= sum(target)
        results['all at least K4'] += all(a >= b for a, b in zip(counts, target))
        results['exact vector'] += counts == target
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--budget', type=int, default=120_000, help='swap evaluations per trial')
    parser.add_argument('--shuffles', type=int, default=19, help='number of within-state K4 controls')
    parser.add_argument('--corpus', type=Path, help='pinned Gutenberg archive for a key-free inventory check')
    args = parser.parse_args()
    if args.budget < 0 or args.shuffles < 0:
        parser.error('budget and shuffles must be nonnegative')
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    (direction, offset, tape), = k3_windows(ciphertext, cribs)
    known = {pos for pos, p in cribs}
    slots, fixed = slots_and_anchors(ciphertext, tape, cribs)
    mask = ''.join(ascii_uppercase[fixed[s]] if s in fixed else '?' for s in slots)
    _, first_fixed = slots_and_anchors(ciphertext, tape, cribs[:13])
    predicted = [(i, ascii_uppercase[first_fixed[slots[i - 1]]])
                 for i, _ in cribs[13:] if slots[i - 1] in first_fixed]
    print('Second-fragment letters fixed by the first on this schedule:', predicted)
    free_used = [len({s for s in slots if s // 26 == state and s not in fixed}) for state in range(3)]
    available = [26 - sum(s // 26 == state for s in fixed) for state in range(3)]
    print('Direction, zero-based offset, schedule:', direction, offset, tape)
    print('Plaintext fixed by the two cribs:', mask)
    print('Available labels and distinct free used slots:', list(zip(available, free_used)))
    print('Full readings:', prod(factorial(n) // factorial(n - k) for n, k in zip(available, free_used)))
    winner, reading, tables = search(ciphertext, tape, cribs, args.budget)
    print('K4 best score, reading and decryption tables (dot, dash, silence):', winner, reading, *tables, flush=True)
    rng = Random(93211)
    totals = Counter()
    starts = _scored_starts(len(tape), {i - 1 for i in known})
    for name, passage in heldout_windows().items():
        truth = overlay(passage, cribs)
        tables = []
        for state in range(3):
            row = [fixed.get(state * 26 + c) for c in range(26)]
            remaining = sorted(set(range(26)) - set(row))
            rng.shuffle(remaining)
            tables.append(''.join(ascii_uppercase[remaining.pop() if c is None else c] for c in row))
        plant = encrypt(truth, tape, tables)
        if any(plant[i - 1] != ciphertext[i - 1] for i in known):
            raise AssertionError('A plant changed a crib-site ciphertext letter')
        value, result, _ = search(plant, tape, cribs, args.budget)
        used, given = slots_and_anchors(plant, tape, cribs)
        free = [i for i, slot in enumerate(used) if slot not in given]
        hits = sum(truth[i] == result[i] for i in free)
        totals.update(free=len(free), correct=hits, exact=int(truth == result),
                      wrong_above_truth=int(result != truth and value > score(truth, starts, trigram_table())))
        print(name, hits, '/', len(free), 'score', value)
    rng = Random(93194)
    null = []
    for _ in range(args.shuffles):
        shuffled = shuffle_hidden(ciphertext, tape, cribs, rng)
        value, _, _ = search(shuffled, tape, cribs, args.budget)
        null.append(value)
    print('Planted totals:', dict(totals))
    if null:
        print('Matched null score range:', min(null), max(null))
    print('Matched shuffles at least K4:', sum(s >= winner for s in null), '/', len(null))
    if args.corpus:
        if hashlib.sha256(args.corpus.read_bytes()).hexdigest() != ARCHIVE_SHA256:
            raise ValueError('Unexpected corpus archive SHA-256')
        target = [len({c for s, c in zip(tape, ciphertext) if s == state}) for state in STATES]
        print('Distinct plaintext letters required by state:', target)
        k3_plain = json.loads(DEFAULT_INPUT.with_name('k3.json').read_text())['plaintext']
        print('K3 windows, authentic cribs inserted:', dict(inventory_counts(k3_plain, tape, cribs, target)))
        corpus_totals = Counter()
        with ZipFile(args.corpus) as archive:
            for work in HELD_OUT:
                book = archive_letters(archive, work).decode('ascii')
                corpus_totals.update(inventory_counts(book, tape, cribs, target))
        print('Held-out windows, authentic cribs inserted:', dict(corpus_totals))


if __name__ == '__main__':
    main()
