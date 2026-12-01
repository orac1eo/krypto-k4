"""Search ragged columnar transpositions with a free substitution alphabet."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from random import Random
from string import ascii_uppercase

from periods import ALPHABETS, DEFAULT_INPUT, read_cribs


def grid_route(size, order, upward):
    """List the source indices in output order, with one direction per column."""
    width = len(order)
    result = []
    for col in order:
        positions = range(col, size, width)
        result.extend(reversed(positions) if col in upward else positions)
    return result


def _options(text, cribs, width, inverse, period, shift_after):
    size = len(text)
    short, extra = divmod(size, width)
    alphabet = ALPHABETS["KRYPTOS"]
    for col in range(width):
        length = short + int(col < extra)
        other_long = extra - int(col < extra)
        other_short = width - 1 - other_long
        # Every preceding column contributes short or short + 1 letters.
        starts = {a * (short + 1) + b * short for a in range(other_long + 1)
                  for b in range(other_short + 1)}
        for start in sorted(starts):
            for up in (False, True):
                pairs = set()
                for i, p in cribs:
                    if inverse:
                        if not start <= i < start + length:
                            continue
                        k = i - start
                        row = length - 1 - k if up else k
                        destination = row * width + col
                    else:
                        if i % width != col:
                            continue
                        row = i // width
                        k = length - 1 - row if up else row
                        destination = start + k
                    c = text[destination]
                    if period:
                        phase = (destination if shift_after else i) % period
                        pairs.add((phase, (alphabet.index(c) - alphabet.index(p)) % 26))
                    else:
                        pairs.add((p, c))
                one_value = len({p for p, _ in pairs}) == len(pairs)
                if one_value and (period or len({c for _, c in pairs}) == len(pairs)):
                    yield col, start, length, up, pairs


def count_routes(text, cribs, width, inverse=False, period=0, shift_after=False, on_route=None):
    """Count routes admitting a bijection or a KRYPTOS-alphabet periodic shift."""
    if not 1 <= width <= len(text):
        raise ValueError("width must be between one and the text length")
    if period < 0:
        raise ValueError("period must be nonnegative")
    options = list(_options(text, [(i - 1, p) for i, p in cribs],
                            width, inverse, period, shift_after))
    columns = [0] * width
    cells = [0] * len(text)
    by_plain = defaultdict(int)
    by_cipher = defaultdict(int)
    by_pair = defaultdict(int)
    for i, (col, start, length, up, pairs) in enumerate(options):
        bit = 1 << i
        columns[col] |= bit
        for pos in range(start, start + length):
            cells[pos] |= bit
        for p, c in pairs:
            by_plain[p] |= bit
            by_cipher[c] |= bit
            by_pair[p, c] |= bit

    conflicts = []
    intervals = []
    for col, start, length, up, pairs in options:
        blocked = columns[col]
        for pos in range(start, start + length):
            blocked |= cells[pos]
        for p, c in pairs:
            forbidden = by_plain[p] if period else by_plain[p] | by_cipher[c]
            blocked |= forbidden & ~by_pair[p, c]
        conflicts.append(blocked)
        intervals.append(((1 << length) - 1) << start)

    # Cover every column and every output cell exactly once. Repeated letter
    # pairs across chunks may coincide but no label may acquire a second mate.
    count_bits = getattr(int, "bit_count", lambda mask: bin(mask).count("1"))
    base, extra = divmod(len(text), width)
    tileable = {a * (base + 1) + b * base for a in range(extra + 1)
                for b in range(width - extra + 1)}
    successful = {}

    @lru_cache(maxsize=65_536)
    def visit(live, remaining, empty):
        if not remaining:
            return 1
        best = live
        fewest = len(options) + 1
        unfilled = remaining
        while unfilled:
            bit = unfilled & -unfilled
            unfilled ^= bit
            choices = live & columns[bit.bit_length() - 1]
            n = count_bits(choices)
            if not n:
                return 0
            if n < fewest:
                best, fewest = choices, n
        # Covering the first cell in each gap also forces the chunk boundary.
        starts = empty & ~(empty << 1)
        while starts:
            bit = starts & -starts
            starts ^= bit
            start = bit.bit_length() - 1
            tail = ~(empty >> start)
            gap = (tail & -tail).bit_length() - 1
            if gap not in tileable:
                return 0
            choices = live & cells[start]
            n = count_bits(choices)
            if not n:
                return 0
            if n < fewest:
                best, fewest = choices, n
        total = 0
        while best:
            bit = best & -best
            best ^= bit
            i = bit.bit_length() - 1
            col = options[i][0]
            child = (live & ~conflicts[i], remaining ^ (1 << col), empty ^ intervals[i])
            count = visit(*child)
            total += count
            if count and on_route is not None:
                successful.setdefault((live, remaining, empty), set()).add((i, child))
        return total

    initial = (1 << len(options)) - 1, (1 << width) - 1, (1 << len(text)) - 1
    answer = visit(*initial)
    visit.cache_clear()
    if on_route is not None and answer:
        def emit(state, path):
            if not state[1]:
                chunks = sorted((options[i] for i in path), key=lambda opt: opt[1])
                order = [opt[0] for opt in chunks]
                upward = {opt[0] for opt in chunks if opt[3]}
                on_route(grid_route(len(text), order, upward))
                return
            for i, child in successful[state]:
                emit(child, path + [i])

        emit(initial, [])
    return answer


def plant(text, cribs, width, inverse, rng):
    """Keep the K4 inventory and known letters, then encrypt in a random route."""
    counts = Counter(text)
    required = Counter(p for _, p in cribs)
    alphabet = {}
    for p in sorted(required, key=required.get, reverse=True):
        choices = sorted(c for c, n in counts.items() if n >= required[p]
                         and c not in alphabet.values())
        alphabet[p] = rng.choice(choices)
        counts[alphabet[p]] -= required[p]
    hidden = list(counts.elements())
    rng.shuffle(hidden)
    fixed = {i - 1: alphabet[p] for i, p in cribs}
    mapped = [fixed[i] if i in fixed else hidden.pop() for i in range(len(text))]
    order = rng.sample(range(width), width)
    upward = {col for col in order if rng.randrange(2)}
    route = grid_route(len(text), order, upward)
    if inverse:
        result = [""] * len(text)
        for i, j in enumerate(route):
            result[j] = mapped[i]
        return "".join(result)
    return "".join(mapped[i] for i in route)


def controls(text, cribs):
    rng = Random(20261206)
    for width in (7, 10, 14):
        for inverse in (False, True):
            fits = []
            for _ in range(2):
                planted = plant(text, cribs, width, inverse, rng)
                if Counter(planted) != Counter(text):
                    raise AssertionError("Planted inventory differs from K4")
                fits.append(count_routes(planted, cribs, width, inverse))
            print("Planted width", width, "inverse", inverse, "fitting routes", fits)
    rng = Random(20261208)
    alphabet = ALPHABETS["KRYPTOS"]
    for period in (8, 10):
        key = [rng.randrange(26) for _ in range(period)]
        for inverse in (False, True):
            order = rng.sample(range(14), 14)
            route = grid_route(len(text), order, {c for c in order if rng.randrange(2)})
            dest = route if inverse else [route.index(i) for i in range(len(text))]
            for after in (False, True):
                planted = [rng.choice(alphabet) for _ in text]
                for pos, p in cribs:
                    i, j = pos - 1, dest[pos - 1]
                    offset = key[(j if after else i) % period]
                    planted[j] = alphabet[(alphabet.index(p) + offset) % 26]
                n = count_routes(planted, cribs, 14, inverse, period, after)
                print("Planted width 14 period", period, "inverse", inverse,
                      "shift after", after, "fitting routes", n)
    rng = Random(20261207)
    direct = inverse = either = 0
    for _ in range(99):
        shuffled = "".join(rng.sample(text, len(text)))
        a = count_routes(shuffled, cribs, 14)
        b = count_routes(shuffled, cribs, 14, inverse=True)
        direct += a > 0
        inverse += b > 0
        either += a + b > 0
    print("Shuffles with a fitting width-14 route (direct, inverse, either), out of 99:",
          direct, inverse, either)


def direct_route_evidence(text, cribs, width):
    """Aggregate letter domains and parity violations across fitting direct routes."""
    known = {pos - 1 for pos, p in cribs}
    unnamed = set(ascii_uppercase) - {p for _, p in cribs}
    domains = {i: set() for i in range(len(text)) if i not in known}
    bits = [(i + 1 + ascii_uppercase.index(c)) % 2 for i, c in enumerate(text)]
    crib_bits = {p: bits[pos - 1] for pos, p in cribs}
    cribs_agree = all(crib_bits[p] == bits[pos - 1] for pos, p in cribs)
    mismatches = Counter()
    anchored = Counter()

    def collect(sources):
        reordered = [""] * len(text)
        for j, i in enumerate(sources):
            reordered[i] = text[j]
        labels = {reordered[i - 1]: p for i, p in cribs}
        # All occurrences of the same restored symbol have one plaintext
        # letter. Fit an arbitrary parity to each class, then keep the
        # parity of every class observed at the cribs if they agree.
        counts = defaultdict(lambda: [0, 0])
        for symbol, bit in zip(reordered, bits):
            counts[symbol][bit] += 1
        mismatches[sum(min(pair) for pair in counts.values())] += 1
        if cribs_agree:
            errors = sum(pair[1 - crib_bits[labels[s]]] if s in labels else min(pair)
                         for s, pair in counts.items())
            anchored[errors] += 1
        for i, allowed in domains.items():
            if reordered[i] in labels:
                allowed.add(labels[reordered[i]])
            else:
                allowed.update(unnamed)

    routes = count_routes(text, cribs, width, on_route=collect)
    return routes, domains, mismatches, anchored


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--width", type=int, help="test this width in both senses")
    parser.add_argument("--period", type=int, choices=(8, 10),
                        help="use an unknown periodic KRYPTOS-alphabet Vigenère key")
    parser.add_argument("--controls", action="store_true", help="run planted and shuffled tests")
    parser.add_argument("--domains", action="store_true", help="print direct monoalphabetic domains")
    args = parser.parse_args()
    text, cribs = read_cribs(DEFAULT_INPUT)
    if args.domains:
        if not args.width or args.period or args.controls:
            parser.error("--domains needs --width and a monoalphabetic search")
        count, domains, mismatches, anchored = direct_route_evidence(text, cribs, args.width)
        print("Compatible direct routes", count)
        print("Optimized parity exceptions: routes", dict(sorted(mismatches.items())))
        print("Crib-anchored parity exceptions: routes", dict(sorted(anchored.items())))
        print("Domain size: positions", dict(sorted(Counter(map(len, domains.values())).items())))
        smallest = min(map(len, domains.values()))
        for i, letters in domains.items():
            if count and len(letters) == smallest:
                print("Position", i + 1, "allows", "".join(sorted(letters)))
    elif args.controls:
        controls(text, cribs)
    elif not args.period:
        print("Width, fitting direct routes, fitting inverse routes")
        for width in ([args.width] if args.width else range(2, 18)):
            print(width, *(count_routes(text, cribs, width, inv) for inv in (False, True)), flush=True)
    else:
        for width in ([args.width] if args.width else range(2, 15)):
            for inverse in (False, True):
                results = [count_routes(text, cribs, width, inverse, args.period, after)
                           for after in (False, True)]
                print("Width", width, "inverse", inverse, "shift before/after", *results, flush=True)
