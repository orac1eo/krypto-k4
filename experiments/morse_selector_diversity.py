"""Count compatible Morse schedules and minimize their substitution-table inventories."""

import argparse
from functools import lru_cache
from itertools import combinations

from morse_pulses import signal
from morse_selectors import LETTERS, STATES, MorseText, grammar_fits
from periods import DEFAULT_INPUT, read_cribs


def transition_table(grammars):
    """Determinize the union so each physical waveform has exactly one accepting path."""
    start = tuple(frozenset(grammar.nodes) for grammar in grammars)
    subsets = [start]
    index = {start: 0}
    transitions = []
    for subset in subsets:
        row = []
        for state in STATES:
            nxt = tuple(frozenset(grammar.step(nodes, state))
                        for grammar, nodes in zip(grammars, subset))
            if not any(nxt):
                row.append(-1)
                continue
            if nxt not in index:
                index[nxt] = len(subsets)
                subsets.append(nxt)
            row.append(index[nxt])
        transitions.append(row)
    return transitions


def count_schedules(transitions, choices):
    @lru_cache(maxsize=None)
    def count(i, node):
        if i == len(choices):
            return 1
        return sum(count(i + 1, nxt) for s in choices[i]
                   if (nxt := transitions[node][s]) >= 0)

    total = count(0, 0)
    count.cache_clear()
    return total


def inventory_total(transitions, ciphertext, choices, count):
    """Sum distinct (state, letter) counts over all compatible schedules."""
    total = 0
    for letter in sorted(set(ciphertext)):
        for state in range(len(STATES)):
            absent = [tuple(s for s in legal if s != state) if c == letter else legal
                      for legal, c in zip(choices, ciphertext)]
            total += count - count_schedules(transitions, absent)
    return total


def minimum_forced(transitions, ciphertext, choices, anchors):
    """Minimize hidden sites that repeat a known cipher letter in the same table."""
    occupied = {(ciphertext[i], state) for i, state in anchors.items()}
    infinity = len(ciphertext) + 1

    @lru_cache(maxsize=None)
    def cost(i, node):
        if i == len(ciphertext):
            return 0
        return min((cost(i + 1, nxt) + (i not in anchors and (ciphertext[i], s) in occupied)
                    for s in choices[i] if (nxt := transitions[node][s]) >= 0), default=infinity)

    value = cost(0, 0)
    cost.cache_clear()
    return value if value < infinity else None


def tile_spans(groups, gaps, domains):
    """Enumerate complete timed letters, allowing either end of the window to cut one."""
    n = len(domains)
    spans = set()
    for group in groups:
        for gap in gaps:
            tile = signal([group]) + '_' * gap
            for start in range(1 - len(tile), n):
                left, right = max(0, start), min(n, start + len(tile))
                pattern = tile[left - start:right - start]
                if all(s in domains[i] for i, s in enumerate(pattern, left)):
                    spans.add((left, right, pattern))
    return sorted(spans)


def minimum_inventory(ciphertext, domains, groups, gaps, solver):
    """Return an attaining waveform and establish infeasibility below its score."""
    from pysat.card import ITotalizer
    from pysat.formula import IDPool
    from pysat.solvers import Solver

    variables = IDPool()
    tones = [{s: variables.id(('tone', i, s)) for s in choices}
             for i, choices in enumerate(domains)]
    clauses = []
    for row in tones:
        clauses.append(list(row.values()))
        clauses.extend([-a, -b] for a, b in combinations(row.values(), 2))

    n = len(ciphertext)
    boundary = [variables.id(('boundary', i)) for i in range(n + 1)]
    outgoing = [[] for _ in range(n)]
    clauses.append([boundary[0]])
    for left, right, pattern in tile_spans(groups, gaps, domains):
        edge = variables.id(('tile', left, pattern))
        outgoing[left].append(edge)
        clauses.append([-edge, boundary[right]])
        clauses.extend([-edge, tones[i][s]] for i, s in enumerate(pattern, left))
    clauses.extend([-boundary[i], *edges] for i, edges in enumerate(outgoing))

    # Each distinct ciphertext letter contributes one base slot. Two threshold
    # literals pay for its second and third occupied states when present.
    alphabet = sorted(set(ciphertext))
    occupied = {(c, s): variables.id(('slot', c, s)) for c in alphabet for s in STATES}
    for c, row in zip(ciphertext, tones):
        clauses.extend([-tone, occupied[c, s]] for s, tone in row.items())
    extras = []
    for c in alphabet:
        slots = [occupied[c, s] for s in STATES]
        two = variables.id(('two', c))
        three = variables.id(('three', c))
        clauses.extend([-a, -b, two] for a, b in combinations(slots, 2))
        clauses.append([-slot for slot in slots] + [three])
        extras.extend([two, three])

    best = None
    with ITotalizer(extras, ubound=len(extras), top_id=variables.top) as counter:
        with Solver(name=solver, bootstrap_with=clauses + counter.cnf.clauses) as sat:
            bounds = []
            while sat.solve(assumptions=bounds):
                model = set(sat.get_model())
                best = ''.join(next(s for s, tone in row.items() if tone in model) for row in tones)
                extra_count = len(set(zip(best, ciphertext))) - len(alphabet)
                if extra_count == 0:
                    break
                bounds = [-counter.rhs[extra_count - 1]]
    if best and MorseText(groups, gaps).domains(best) is None:
        raise AssertionError('Interval solver returned a waveform outside the source grammar')
    return best


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--solver', help='also establish minima with a python-sat solver, e.g. cd195')
    args = parser.parse_args()
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    orientations = {'forward': LETTERS, 'reverse': [g[::-1] for g in LETTERS]}
    for gaps in ((3,), (3, 7)):
        grammars = {d: MorseText(groups, gaps) for d, groups in orientations.items()}
        cases = {}
        for direction, grammar in grammars.items():
            for a, b, domains in grammar_fits(grammar, ciphertext, cribs)[2]:
                cases.setdefault(a + b, {})[direction] = domains

        for label, directions in (('forward', ['forward']), ('reverse', ['reverse']),
                                  ('either', ['forward', 'reverse'])):
            transitions = transition_table([grammars[d] for d in directions])
            total_count = total_inventory = 0
            forced = []
            minima = []
            for pattern, fits in sorted(cases.items()):
                if not any(d in fits for d in directions):
                    continue
                domains = [set.union(*(fits[d][i] for d in directions if d in fits))
                           for i in range(len(ciphertext))]
                choices = [tuple(j for j, s in enumerate(STATES) if s in ds) for ds in domains]
                anchors = {i - 1: STATES.index(s) for (i, _), s in zip(cribs, pattern)}
                count = count_schedules(transitions, choices)
                total_count += count
                total_inventory += inventory_total(transitions, ciphertext, choices, count)
                forced.append(minimum_forced(transitions, ciphertext, choices, anchors))
                if args.solver and len(directions) == 1:
                    tape = minimum_inventory(ciphertext, domains, orientations[label], gaps, args.solver)
                    if tape is None or any(tape[i] != STATES[s] for i, s in anchors.items()):
                        raise AssertionError('The minimum must have a witness satisfying the crib template')
                    minimum = len(set(zip(tape, ciphertext)))
                    minima.append(minimum)
                    print(gaps, label, 'state at 74', pattern[-1], 'minimum', minimum, tape)
            print(gaps, label, 'unique schedules', total_count, 'inventory sum', total_inventory,
                  'mean', round(total_inventory / total_count, 4), 'minimum hidden sites fixed', min(forced))
            if minima:
                print(gaps, label, 'minimum inventory', min(minima))


if __name__ == '__main__':
    main()
