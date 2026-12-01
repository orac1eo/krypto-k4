"""Find the shortest freely chosen key compatible with unknown interruptions."""

import argparse
import hashlib
import json
import random
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import accumulate, product
from pathlib import Path
from string import ascii_uppercase
from zipfile import ZipFile

from english_model import ARCHIVE_SHA256, HELD_OUT, archive_letters, trigram_counts
from periods import ALPHABETS, DEFAULT_INPUT, read_cribs


@lru_cache(maxsize=None)
def transitions(lo, hi, gap, phase):
    """Phases reachable after gap characters from a single current phase."""
    active = 1 << phase
    mask = (1 << hi) - 1
    for _ in range(gap):
        restart = bool(active >> (lo - 1))
        active = ((active << 1) & mask) | restart
    return tuple(i for i in range(hi) if active & (1 << i))


def fit(size, observations, lo, hi, fixed_key=None):
    """Find phases and ranks, or prove no segmentation fits the observations."""
    if hi < lo or len({rank for _, rank in observations}) > hi:
        return None
    key = [-1] * hi if fixed_key is None else list(fixed_key)
    if len(key) != hi:
        raise ValueError("A fixed key must have one rank per phase")
    phases = []

    def visit(i, prev_pos, prev_phase):
        if i == len(observations):
            return any(s + 1 >= lo for s in transitions(lo, hi, size - prev_pos, prev_phase))
        pos, rank = observations[i]
        for phase in transitions(lo, hi, pos - prev_pos, prev_phase):
            old = key[phase]
            if old != -1 and old != rank:
                continue
            key[phase] = rank
            phases.append(phase)
            if visit(i + 1, pos, phase):
                return True
            phases.pop()
            key[phase] = old
        return False

    if visit(0, 1, 0):
        return tuple(key), tuple(phases)
    return None


def degree_bounds(observations):
    """Lower bounds on length and maximum symbol multiplicity for any reset rank."""
    observed = {rank for _, rank in observations}
    predecessors = defaultdict(set)
    successors = defaultdict(set)
    for (left, x), (right, y) in zip(observations, observations[1:]):
        if right == left + 1:
            successors[x].add(y)
            predecessors[y].add(x)
    lengths, multiplicities = [], []
    for reset in range(26):
        copies = []
        for rank in observed | {reset}:
            incoming = 0 if rank == reset else len(predecessors[rank])
            outgoing = len(successors[rank] - {reset})
            copies.append(max(1, incoming, outgoing))
        lengths.append(sum(copies))
        multiplicities.append(max(copies))
    return min(lengths), min(multiplicities)


def minimum(size, observations, lo):
    start = max(lo, degree_bounds(observations)[0])
    for hi in range(start, size + 1):
        witness = fit(size, observations, lo, hi)
        if witness is not None:
            return hi, witness
    raise AssertionError("A single segment the size of the message must fit")


def shifts(ciphertext, cribs, plain_alpha, cipher_alpha, sign):
    return [(pos, (cipher_alpha.index(ciphertext[pos - 1]) + sign * plain_alpha.index(letter)) % 26)
            for pos, letter in cribs]


def direct_minimum(values, lo):
    """Independent oracle for short controls: enumerate every full segmentation."""
    best = len(values)
    for separators in range(1 << (len(values) - 1)):
        cuts = [0] + [i for i in range(1, len(values)) if separators & (1 << (i - 1))]
        cuts.append(len(values))
        segments = list(zip(cuts, cuts[1:]))
        lengths = [b - a for a, b in segments]
        if min(lengths) < lo or max(lengths) >= best:
            continue
        slots = defaultdict(set)
        for a, b in segments:
            for phase, rank in enumerate(values[a:b]):
                if rank is not None:
                    slots[phase].add(rank)
        if all(len(ranks) == 1 for ranks in slots.values()):
            best = max(lengths)
    return best


def mandatory_runs(observations, first_rank):
    """Cut before each possible restart. Every remaining run occurs in the key."""
    runs = []
    for i, (pos, rank) in enumerate(observations):
        if not i or observations[i - 1][0] + 1 != pos or rank == first_rank:
            runs.append([])
        runs[-1].append(rank)
    return sorted(runs, key=len, reverse=True)


def differences(ranks):
    return bytes((b - a) % 26 for a, b in zip(ranks, ranks[1:]))


def span_layouts(ranks, length, first):
    """Enumerate all partial keys for a single crib with free opening phase."""
    possible = [i for i in range(1, len(ranks)) if ranks[i] == first]
    for breaks in product((False, True), repeat=len(possible)):
        cuts = [i for i, used in zip(possible, breaks) if used]
        pieces = [ranks[a:b] for a, b in zip([0] + cuts, cuts + [len(ranks)])]
        for origin in range(length - len(pieces[0]) + 1):
            key = {0: first}
            placed = [(origin, pieces[0])] + [(0, part) for part in pieces[1:]]
            for start, part in placed:
                if start + len(part) > length:
                    break
                slots = dict(enumerate(part, start))
                if any(i in key and rank != key[i] for i, rank in slots.items()):
                    break
                key.update(slots)
            else:
                yield key


def overlapping_keys(left, right, length):
    """Join the two crib layouts. An unobserved key slot has rank -1."""
    keys = set()
    for first in range(26):
        left_keys = span_layouts(left, length, first)
        right_keys = span_layouts(right, length, first)
        for a, b in product(left_keys, right_keys):
            if all(a.get(i, rank) == rank for i, rank in b.items()):
                merged = {**a, **b}
                keys.add(tuple(merged.get(i, -1) for i in range(length)))
    return sorted(keys)


def complete_keys(observations, length):
    """Enumerate full keys at a specified length, conditioning on both cribs."""
    spans = []
    for i, (pos, rank) in enumerate(observations):
        if not i or pos != observations[i - 1][0] + 1:
            spans.append([])
        spans[-1].append(rank)
    left, right = spans
    keys = set()
    for pattern in overlapping_keys(left, right, length):
        holes = [i for i, rank in enumerate(pattern) if rank == -1]
        for ranks in product(range(26), repeat=len(holes)):
            key = list(pattern)
            for i, rank in zip(holes, ranks):
                key[i] = rank
            keys.add(tuple(key))
    return sorted(keys)


def live_phases(size, observations, key):
    """Phases at each position supported by at least one full segmentation."""
    known = dict(observations)
    limit = (1 << len(key)) - 1
    rank_phases = defaultdict(int)
    for i, rank in enumerate(key):
        rank_phases[rank] |= 1 << i
    reachable = 1
    phases = []
    for pos in range(1, size + 1):
        if pos in known:
            reachable &= rank_phases[known[pos]]
        if not reachable:
            return []
        phases.append(reachable)
        reachable = ((reachable << 1) & limit) | 1
    for i in range(size - 2, -1, -1):
        if not phases[i + 1] & 1:
            phases[i] &= phases[i + 1] >> 1
    return phases


def forced_runs(domains, known):
    """Maximal runs of forced plaintext outside the supplied observations."""
    runs = []
    for pos, letters in enumerate(domains, 1):
        if len(letters) == 1 and pos not in known:
            if runs and runs[-1][0] + len(runs[-1][1]) == pos:
                runs[-1][1] += next(iter(letters))
            else:
                runs.append([pos, next(iter(letters))])
    return runs


def shortest_readings(ciphertext, observations, length):
    """For each minimum-length K4 key, report exact marginal plaintext domains."""
    for (p, c, sign), obs in observations:
        assert not complete_keys(obs, length - 1)
        for key in complete_keys(obs, length):
            live = live_phases(len(ciphertext), obs, key)
            if live:
                domains = []
                for ch, phases in zip(ciphertext, live):
                    cipher_rank = ALPHABETS[c].index(ch)
                    domains.append({ALPHABETS[p][(sign * (rank - cipher_rank)) % 26]
                                    for i, rank in enumerate(key) if phases & (1 << i)})
                yield (p, c, sign), key, domains


def minimum_unseen(ciphertext, key, convention, live, seen):
    """Fewest out-of-corpus trigram occurrences on any legal full reading."""
    p, c, sign = convention
    states = {(0, ""): 0}
    for letter, mask in zip(ciphertext, live):
        cipher_rank = ALPHABETS[c].index(letter)
        following = {}
        for (phase, tail), cost in states.items():
            if not mask & (1 << phase):
                continue
            plain = ALPHABETS[p][(sign * (key[phase] - cipher_rank)) % 26]
            triple = tail + plain
            new_cost = cost + (len(triple) == 3 and triple not in seen)
            next_phases = (0, phase + 1) if phase + 1 < len(key) else (0,)
            for new_phase in next_phases:
                state = new_phase, triple[-2:]
                following[state] = min(new_cost, following.get(state, new_cost))
        states = following
    return min(states.values())


def window_histogram(book, seen, size, spans=()):
    """Count unseen trigram occurrences, optionally inserting the public cribs."""
    absent = [book[i:i + 3] not in seen for i in range(len(book) - 2)]
    prefixes = list(accumulate(absent, initial=0))
    replacements = []
    pairs = ["".join(pair) for pair in product(ascii_uppercase, repeat=2)]
    for start, fragment in spans:
        end = start + len(fragment)
        # Both public spans have two untouched letters on either side.
        inside = sum(fragment[i:i + 3] not in seen for i in range(len(fragment) - 2))
        left = {ab: (ab + fragment[0] not in seen) + (ab[1] + fragment[:2] not in seen)
                for ab in pairs}
        right = {ab: (fragment[-2:] + ab[0] not in seen) + (fragment[-1] + ab not in seen)
                 for ab in pairs}
        replacements.append((start, end, inside, left, right))
    histogram = Counter()
    for offset in range(len(book) - size + 1):
        count = prefixes[offset + size - 2] - prefixes[offset]
        for start, end, inside, left, right in replacements:
            a, b = offset + start, offset + end
            count -= prefixes[b] - prefixes[a - 2]
            count += inside + left[book[a - 2:a]] + right[book[b:b + 2]]
        histogram[count] += 1
    return histogram


def screen_sources(texts, observations):
    """Necessary substrings, allowing either reading direction, rank sign and rotation."""
    reflected = bytes.maketrans(bytes(range(26)), bytes((-x) % 26 for x in range(26)))
    hits = []
    for name, alphabet in ALPHABETS.items():
        ranks = bytes.maketrans(alphabet.encode(), bytes(range(26)))
        streams = []
        for text in texts:
            forward = differences(text.translate(ranks))
            streams.extend((forward, forward[::-1].translate(reflected)))
        # A separator outside the rank alphabet keeps book ends from being joined.
        pool = bytes([255]).join(streams)
        contains = lru_cache(maxsize=None)(pool.__contains__)
        for label, obs in observations:
            for first in range(26):
                patterns = [differences(run) for run in mandatory_runs(obs, first)]
                for sign in (-1, 1):
                    needles = (v if sign == 1 else v.translate(reflected) for v in patterns)
                    if all(contains(needle) for needle in needles):
                        hits.append((label, name, first, sign))
    return hits


def read_sources(gutenberg):
    k3 = json.loads(DEFAULT_INPUT.with_name("k3.json").read_text(encoding="utf-8"))
    sources = [k3[key].encode("ascii") for key in ("plaintext", "ciphertext")]
    if gutenberg is not None:
        if hashlib.sha256(gutenberg.read_bytes()).hexdigest() != ARCHIVE_SHA256:
            raise ValueError("Unexpected Gutenberg archive SHA-256")
        with ZipFile(gutenberg) as archive:
            for name in archive.namelist():
                if name.endswith(".txt"):
                    sources.append(archive_letters(archive, Path(name).stem))
    return sources


def controls():
    rng = random.Random(1929)
    for _ in range(80):
        values = [rng.choice([None, 0, 1, 2]) for _ in range(8)]
        obs = [(i, val) for i, val in enumerate(values, 1) if val is not None]
        for lo in range(1, 5):
            if minimum(len(values), obs, lo)[0] != direct_minimum(values, lo):
                raise AssertionError("Disagreement with full enumeration")
    plain = "THISCIPHERCANBEUSEDWITHANYOFTHEPERIODICS"
    cipher = "HYIFQZPUKVQRBSEIJEQKZTVOBPOSZVSGSIICUIPY"
    alphabet = ascii_uppercase
    obs = shifts(cipher, list(enumerate(plain, 1)), alphabet, alphabet, -1)
    key = [alphabet.index(c) for c in "ORANGE"]
    result = fit(len(cipher), obs, 1, len(key), key)
    if len(plain) != len(cipher) or result is None or max(result[1]) != len(key) - 1:
        raise AssertionError("ACA ORANGE control failed")
    # Plant the fixed key backwards, with an independent alphabet, reflection and shift.
    shifted = bytes(ord(ALPHABETS["KRYPTOS"][(11 - rank) % 26]) for rank in reversed(key))
    source = b"PRELUDE" + shifted + b"AFTERWORD"
    if ("ACA", "KRYPTOS", key[0], -1) not in screen_sources([source], [("ACA", obs)]):
        raise AssertionError("Planted source-screen control failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shuffles", type=int, default=100)
    parser.add_argument("--seed", type=int, default=1929)
    parser.add_argument("--gutenberg", type=Path, help="pinned NLTK Gutenberg archive")
    args = parser.parse_args()
    if args.shuffles < 0:
        parser.error("--shuffles must be nonnegative")
    controls()
    ct, cribs = read_cribs(DEFAULT_INPUT)
    conventions = [(p, c, s) for p, c in product(ALPHABETS, repeat=2) for s in (-1, 1)]
    print("plain cipher formula | degree bounds (length, copies) | exact length, minimum segment = 1,2,3,4")
    observations = []
    minima = []
    for p, c, s in conventions:
        obs = shifts(ct, cribs, ALPHABETS[p], ALPHABETS[c], s)
        observations.append(((p, c, s), obs))
        results = [minimum(len(ct), obs, lo)[0] for lo in range(1, 5)]
        minima.append(results[0])
        print(p, c, "C-P" if s == -1 else "C+P", degree_bounds(obs), *results)
    sources = read_sources(args.gutenberg)
    source_hits = screen_sources(sources, observations)
    print("Source texts, total letters, surviving pattern sets:",
          len(sources), sum(map(len, sources)), len(source_hits))
    if source_hits:
        print(source_hits)
    print("Keys at the overall minimum and their longest forced off-crib runs:")
    known = dict(cribs)
    combined = [set() for _ in ct]
    for convention, key, domains in shortest_readings(ct, observations, min(minima)):
        for union, letters in zip(combined, domains):
            union.update(letters)
        start, run = max(forced_runs(domains, known), key=lambda pair: len(pair[1]))
        absent = [run[i:i + 3] for i in range(len(run) - 2)
                  if not any(run[i:i + 3].encode("ascii") in text for text in sources)]
        print(convention, "".join(ascii_uppercase[r] for r in key), start, run,
              "absent trigrams", absent)
    print("Hidden positions with at most three letters across those keys:",
          [(i, "".join(sorted(domain))) for i, domain in enumerate(combined, 1)
           if i not in known and len(domain) <= 3])
    counts = (n for row in trigram_counts() for n in row)
    seen = {"".join(gram) for gram, n in zip(product(ascii_uppercase, repeat=3), counts) if n}
    inventories = [("training books", seen)]
    if args.gutenberg:
        archive_seen = set()
        for source in sources[2:]:
            book = source.decode("ascii")
            archive_seen.update(map("".join, zip(book, book[1:], book[2:])))
        inventories.append(("full archive", archive_seen))
        held_out = Counter()
        overlaid = Counter()
        spans = []
        for i, ch in cribs:
            if not spans or i - 1 != spans[-1][0] + len(spans[-1][1]):
                spans.append([i - 1, ch])
            else:
                spans[-1][1] += ch
        with ZipFile(args.gutenberg) as archive:
            for work in HELD_OUT:
                book = archive_letters(archive, work).decode("ascii")
                held_out.update(window_histogram(book, seen, len(ct)))
                overlaid.update(window_histogram(book, seen, len(ct), spans))
        print("Unseen training trigrams in 97-letter held-out windows:", sorted(held_out.items()))
        print("Unseen training trigrams after inserting the K4 cribs:", sorted(overlaid.items()))
    for length in (min(minima), min(minima) + 1):
        # The cribs leave at most one unspecified slot in these partial keys.
        histograms = {name: Counter() for name, _ in inventories}
        for convention, obs in observations:
            for key in complete_keys(obs, length):
                live = live_phases(len(ct), obs, key)
                if live:
                    for name, inventory in inventories:
                        fewest = minimum_unseen(ct, key, convention, live, inventory)
                        histograms[name][fewest] += 1
        for name, histogram in histograms.items():
            print("Length, inventory, minimum unseen trigram occurrences per key:",
                  length, name, sorted(histogram.items()))
    rng = random.Random(args.seed)
    histogram = Counter()
    for _ in range(args.shuffles):
        sampled = list(ct)
        # Preserve the ciphertext histogram, even within the 24 aligned sites.
        letters = [ct[pos - 1] for pos, _ in cribs]
        rng.shuffle(letters)
        for (pos, _), ch in zip(cribs, letters):
            sampled[pos - 1] = ch
        smallest = min(minimum(len(ct), shifts(sampled, cribs, ALPHABETS[p], ALPHABETS[c], s), 1)[0]
                       for p, c, s in conventions)
        histogram[smallest] += 1
    print("Minimum over eight conventions, shuffled controls:", sorted(histogram.items()))


if __name__ == "__main__":
    main()
