"""Exact crib constraints for geometric ragged spirals and periodic shifts."""

from collections import Counter
import json
from pathlib import Path

from material_clue import CONVENTIONS
from periodic_key_sums import PRIMARY, design, dual_weights, fit
from periods import DEFAULT_INPUT, read_cribs
from worksheet_phased_wheels import observations


def spiral(length, width, corner, clockwise):
    height = (length + width - 1) // width
    result = []
    for depth in range((min(width, height) + 1) // 2):
        top, left, bottom, right = depth, depth, height - 1 - depth, width - 1 - depth
        ring = [(top, c) for c in range(left, right + 1)]
        ring += [(r, right) for r in range(top + 1, bottom + 1)]
        if bottom > top:
            ring += [(bottom, c) for c in range(right - 1, left - 1, -1)]
        if right > left:
            ring += [(r, left) for r in range(bottom - 1, top, -1)]
        start = [(top, left), (top, right), (bottom, right), (bottom, left)][corner]
        k = ring.index(start)
        step = 1 if clockwise else -1
        if top == bottom or left == right:
            step = 1 if k == 0 else -1
        result.extend(r * width + c for r, c in (ring[(k + step * j) % len(ring)] for j in range(len(ring)))
                      if r * width + c < length)
    return tuple(result)


def routes(length):
    seen = {}
    for width in range(2, length):
        for corner in range(4):
            for clockwise in (False, True):
                route = spiral(length, width, corner, clockwise)
                for outward in (False, True):
                    forward = route[::-1] if outward else route
                    inverse = tuple(sorted(range(length), key=forward.__getitem__))
                    for inv, candidate in ((False, forward), (True, inverse)):
                        seen.setdefault(candidate, (width, corner, clockwise, outward, inv))
    return seen


def analyze(rows, periods):
    # Input rows retain original plaintext order; the first fragment has 13 letters.
    values = [[(cipher.index(c) + sign * plain.index(p)) % 26 for _, p, c in rows]
              for plain, cipher, sign in CONVENTIONS]
    if len(periods) == 1:
        period = periods[0]
        slots = [i % period for i, _, _ in rows]
        rank = len(set(slots))
        train_rank = len(set(slots[:13]))
        weights = None
    else:
        matrix = design(periods, [i + 1 for i, _, _ in rows])
        rank = [fit(matrix, [0] * len(rows), p)[0] for p in (2, 13)]
        train_rank = [fit(matrix[:13], [0] * 13, p)[0] for p in (2, 13)]
        weights = [[dual_weights(matrix[:13], row, p) for p in (2, 13)] for row in matrix[13:]]
    output = []
    for index, val in enumerate(values):
        if len(periods) == 1:
            known = {}
            trained = True
            for slot, v in zip(slots[:13], val[:13]):
                if known.setdefault(slot, v) != v:
                    trained = False
            predicted = sum(slot in known for slot in slots[13:]) if trained else 0
            excluded = any(slot in known and known[slot] != v for slot, v in zip(slots[13:], val[13:])) if trained else False
            for slot, v in zip(slots[13:], val[13:]):
                if known.setdefault(slot, v) != v:
                    joint = False
                    break
            else:
                joint = trained
            residual = [period - rank] * 2
            ranks = [rank] * 2
            training_ranks = [train_rank] * 2
            prediction_bits = predicted * 2  # Number of prime-field coordinates constrained.
        else:
            trained = all(fit(matrix[:13], val[:13], p) is not None for p in (2, 13))
            joint = all(fit(matrix, val, p) is not None for p in (2, 13))
            predicted = sum(all(w is not None for w in pair) for pair in weights) if trained else 0
            prediction_bits = sum(w is not None for pair in weights for w in pair) if trained else 0
            excluded = trained and any(w is not None and sum(a*b for a, b in zip(w, val[:13])) % p != v % p
                                      for pair, v in zip(weights, val[13:]) for p, w in zip((2, 13), pair))
            residual = [18 - r for r in rank]
            ranks, training_ranks = rank, train_rank
        output.append(dict(convention=index, training=trained, joint=joint, marginal_conflict=excluded,
                           predicted_letters=predicted, constrained_prime_coordinates=prediction_bits,
                           crib_ranks=ranks, training_ranks=training_ranks, residual_dimensions=residual))
    return output


def main():
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    catalogue = routes(len(ciphertext))
    summary = {name: Counter() for name in ('single', 'layered')}
    survivors = []
    for route, label in catalogue.items():
        for order in ('shift-first', 'route-first'):
            rows = observations(ciphertext, cribs, route, order)
            for periods in [(q,) for q in range(1, 27)] + [PRIMARY]:
                family = 'single' if len(periods) == 1 else 'layered'
                counts = summary[family]
                for outcome in analyze(rows, periods):
                    counts['settings'] += 1
                    counts['training_fits'] += outcome['training']
                    counts['joint_fits'] += outcome['joint']
                    if outcome['training']:
                        counts['trained_with_marginal_prediction'] += outcome['constrained_prime_coordinates'] > 0
                        counts['marginal_conflicts'] += outcome['marginal_conflict']
                        counts['joint_only_conflicts'] += not outcome['joint'] and not outcome['marginal_conflict']
                    if outcome['joint']:
                        counts['saturated_joint_fits'] += outcome['crib_ranks'] == [24, 24]
                        counts['joint_with_marginal_prediction'] += outcome['constrained_prime_coordinates'] > 0
                        survivors.append(dict(route=label, order=order, periods=periods, **outcome))
    report = dict(routes=len(catalogue), summary=summary, survivors=survivors)
    path = Path(__file__).resolve().parents[1] / 'data/spiral-periodic-keys.json'
    path.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(dict(routes=len(catalogue), summary=summary), indent=2))


if __name__ == '__main__':
    main()
