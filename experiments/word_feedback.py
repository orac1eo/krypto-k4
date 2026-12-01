"""Fit separate substitution tables for word starts and letters with feedback."""

import argparse
import hashlib
import re
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from random import Random
from zipfile import ZipFile

from english_model import ARCHIVE_SHA256, TRAIN, heldout_windows
from language_controls import overlay
from periods import ALPHABETS, DEFAULT_INPUT, read_cribs


SHORT_WORDS = set("A AS BE CLOCK EAST ER HE I IN LO LOCK NO NOR NORTH O OR ST TH THE".split())


def observations(text, cribs, plain, cipher, anchor):
    known = dict(cribs)
    rows = []
    for pos, p in cribs:
        previous = known.get(pos - 1)
        if previous is None and pos not in anchor:
            continue
        rows.append((pos, p, cipher.index(text[pos - 1]),
                     plain.index(previous) if previous is not None else 0,
                     cipher.index(text[pos - 2]) if pos > 1 else 0))
    return rows


def segmentable(fragment, short_words):
    """Allow any word of six or more letters and the supplied shorter words."""
    end = {0}
    for j in range(1, len(fragment) + 1):
        if any(j - i >= 6 or fragment[i:j] in short_words for i in end):
            end.add(j)
    return len(fragment) in end


def corpus_words(path, cribs):
    """Rebuild the short-word set for substrings entirely inside either crib."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("Unexpected Gutenberg archive SHA-256")
    known = dict(cribs)
    substrings = {
        "".join(known[j] for j in range(i, i + size))
        for i in known for size in range(2, 6)
        if all(j in known for j in range(i, i + size))
    }
    allowed = {"A", "I", "O", "EAST", "NORTH", "CLOCK"}
    with ZipFile(path) as archive:
        for title in TRAIN:
            body = archive.read(f"gutenberg/{title}.txt").partition(b"\n")[2]
            tokens = {word.decode("ascii") for word in re.findall(rb"[A-Z]+", body.upper())
                      if 2 <= len(word) <= 5}
            allowed.update(substrings & tokens)
    return allowed


def reset_constraints(rows, anchor, singletons=None, short_words=None):
    """A conflict between starts forbids selecting both positions as starts."""
    blocked = [0] * len(rows)
    forced = sum(1 << i for i, row in enumerate(rows) if row[0] in anchor)
    known = {r[0]: r[1] for r in rows}
    for i, j in combinations(range(len(rows)), 2):
        pos, p, u, _, _ = rows[i]
        end, q, v, _, _ = rows[j]
        # Two proposed starts delimit one or more complete words. Even
        # inserting additional starts cannot rescue an untileable span.
        interval = range(pos, end)
        impossible_words = (short_words is not None and all(k in known for k in interval)
                            and not segmentable("".join(known[k] for k in interval), short_words))
        if ((p == q) != (u == v) or
                (singletons is not None and end == pos + 1 and p not in singletons) or
                impossible_words):
            blocked[i] |= 1 << j
            blocked[j] |= 1 << i
    return blocked, forced


def covers(rows, b, c, blocked, forced):
    """Yield inclusion witnesses by covering every interior-table conflict."""
    residuals = [(value - b * prior - c * previous) % 26 for _, _, value, prior, previous in rows]
    edges = [(i, j) for i, j in combinations(range(len(rows)), 2)
             if ((rows[i][1] == rows[j][1]) != (residuals[i] == residuals[j]))]
    if any(forced & (1 << i) and mask & forced for i, mask in enumerate(blocked)):
        return

    def visit(starts, forbidden, edge):
        for k in range(edge, len(edges)):
            i, j = edges[k]
            if starts & ((1 << i) | (1 << j)):
                continue
            for pos in (i, j):
                if not forbidden & (1 << pos) and not blocked[pos] & starts:
                    yield from visit(starts | (1 << pos), forbidden, k + 1)
                # The second branch need only consider covers excluding i.
                forbidden |= 1 << pos
            return
        yield starts

    yield from visit(forced, 0, 0)


def scan(text, cribs, anchor, singletons=None, short_words=None):
    counts = Counter()
    example = None
    for plain, cipher in product(ALPHABETS.values(), repeat=2):
        rows = observations(text, cribs, plain, cipher, anchor)
        blocked, forced = reset_constraints(rows, anchor, singletons, short_words)
        for b, c in product(range(26), repeat=2):
            result = min(covers(rows, b, c, blocked, forced), key=lambda v: bin(v).count("1"),
                         default=None)
            if result is not None:
                starts = [r[0] for i, r in enumerate(rows) if result & (1 << i)]
                counts[len(starts)] += 1
                if example is None or len(starts) < len(example[-1]):
                    example = (plain, cipher, b, c, starts)
    return counts, example


def encipher(text, plain, cipher, b, c, starts, initial, interior):
    """Table images are ciphertext letters listed in plaintext rank order."""
    result = []
    for i, ch in enumerate(text):
        rank = plain.index(ch)
        if i + 1 in starts or i == 0:
            result.append(initial[rank])
        else:
            value = (cipher.index(interior[rank]) + b * plain.index(text[i - 1])
                     + c * cipher.index(result[-1])) % 26
            result.append(cipher[value])
    return "".join(result)


def planted_controls(cribs):
    orders = list(product(ALPHABETS.values(), repeat=2))
    for seed, passage in enumerate(heldout_windows().values()):
        rng = Random(81241 + seed)
        plain, cipher = orders[seed % len(orders)]
        truth = overlay(passage, cribs)
        initial, interior = ("".join(rng.sample(cipher, len(cipher))) for _ in range(2))
        b, c = rng.randrange(26), rng.randrange(26)
        starts = {1, 22, 64} | {i for i in range(2, 98) if rng.randrange(5) == 0}
        encrypted = encipher(truth, plain, cipher, b, c, starts, initial, interior)
        rows = observations(encrypted, cribs, plain, cipher, {22, 64})
        blocked, forced = reset_constraints(rows, {22, 64})
        if next(covers(rows, b, c, blocked, forced), None) is None:
            raise AssertionError("Generating feedback coefficients were excluded")


def shuffled_starts(text, cribs, trials):
    rng = Random(82201)
    fits = 0
    for _ in range(trials):
        letters = [text[pos - 1] for pos, _ in cribs]
        rng.shuffle(letters)
        shuffled = overlay(text, [(pos, letter) for (pos, _), letter in zip(cribs, letters)])
        counts, _ = scan(shuffled, cribs, {22})
        fits += bool(counts)
    return fits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, help="rebuild the short-word set from gutenberg.zip")
    parser.add_argument("--shuffles", type=int, default=0, help="shuffle the crib-site ciphertext")
    args = parser.parse_args()
    if args.shuffles < 0:
        parser.error("--shuffles must be nonnegative")
    text, cribs = read_cribs(DEFAULT_INPUT)
    planted_controls(cribs)
    if args.corpus and corpus_words(args.corpus, cribs) != SHORT_WORDS:
        raise ValueError("The short-word fixture disagrees with the source")
    for anchors, singles, words in [({22}, None, None), ({64}, None, None), (set(), None, None),
                                   (set(), "AIO", None), (set(), None, SHORT_WORDS)]:
        counts, example = scan(text, cribs, anchors, singles, words)
        print("Anchors:", sorted(anchors), "singleton restriction:", singles, "short-word test:", bool(words),
              "coefficient settings by minimum starts:", dict(sorted(counts.items())))
        if example:
            print("Minimum candidate (alphabets, b, c, starts):", example)
    # A complete witness for the seven-start bound inside the two spans.
    alphabet = ALPHABETS["A-Z"]
    starts = {1, 21, 26, 28, 31, 34, 64, 67, 70, 72}
    initial, interior = "ANMBGCDEWHIVJQFKLPOSRTUXYZ", "SBODFEHUAJNZKQGLMPCIRTVWXY"
    reading = ""
    for i, letter in enumerate(text):
        if i + 1 in starts:
            reading += alphabet[initial.index(letter)]
        else:
            rank = alphabet.index(letter) - 6 * alphabet.index(reading[-1]) + alphabet.index(text[i - 1])
            reading += alphabet[interior.index(alphabet[rank % 26])]
    assert all(reading[i - 1] == p for i, p in cribs)
    assert encipher(reading, alphabet, alphabet, 6, 25, starts, initial, interior) == text
    print("Seven-start algebraic witness re-encrypts all 97 letters.")
    if args.shuffles:
        print("Shuffled ciphertexts admitting a start at 22:",
              shuffled_starts(text, cribs, args.shuffles), "of", args.shuffles)


if __name__ == "__main__":
    main()
