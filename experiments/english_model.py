"""Train a letter trigram model and select independent 97-letter passages."""

import argparse
import hashlib
import json
import math
import re
from functools import lru_cache
from pathlib import Path
from zipfile import ZipFile


DATA = Path(__file__).resolve().parents[1] / "data"
COUNTS = DATA / "english-trigrams.txt"
WINDOWS = DATA / "english-windows.json"
ARCHIVE_SHA256 = "2d3c3ab548c653944310f37f536443ec85d0a0ad855fcae217a0c9efdce2d611"
TRAIN = ("austen-emma", "chesterton-brown", "melville-moby_dick")
HELD_OUT = ("carroll-alice", "edgeworth-parents", "whitman-leaves")


@lru_cache(maxsize=1)
def trigram_counts():
    return tuple(
        tuple(int(value) for value in row.split())
        for row in COUNTS.read_text(encoding="ascii").splitlines()
    )


def frequency_order():
    """Rank next letters by marginal training count, breaking ties alphabetically."""
    totals = [sum(column) for column in zip(*trigram_counts())]
    order = sorted(range(26), key=lambda i: (-totals[i], i))
    return "".join(chr(65 + i) for i in order)


@lru_cache(maxsize=1)
def trigram_table():
    """Return 1000 * log P(c | ab), rounded, in lexicographic abc order."""
    scores = []
    for counts in trigram_counts():
        denominator = sum(counts) + 13
        scores.extend(round(1000 * math.log((count + 0.5) / denominator)) for count in counts)
    return tuple(scores)


def heldout_windows():
    """Return sample IDs and 97-letter texts in corpus and position order."""
    return json.loads(WINDOWS.read_text(encoding="ascii"))


def archive_letters(archive, work):
    raw = archive.read(f"gutenberg/{work}.txt")
    _, _, body = raw.partition(b"\n")  # Skip the editor's title and author line.
    return re.sub(rb"[^A-Z]", b"", body.upper())


def rebuild(path):
    """Regenerate the checked-in fixtures from the pinned NLTK corpus."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("Unexpected archive SHA-256")
    counts = [0] * 26**3
    windows = {}
    with ZipFile(path) as archive:
        for work in TRAIN:
            letters = archive_letters(archive, work)
            for a, b, c in zip(letters, letters[1:], letters[2:]):
                counts[((a - 65) * 26 + b - 65) * 26 + c - 65] += 1
        for work in HELD_OUT:
            letters = archive_letters(archive, work)
            for numerator in (1, 3, 5, 7):
                start = (len(letters) - 97) * numerator // 8
                windows[f"{work}@{start}"] = letters[start:start + 97].decode("ascii")

    with COUNTS.open("w", encoding="ascii", newline="\n") as output:
        for i in range(0, len(counts), 26):
            print(*counts[i:i + 26], file=output)
    with WINDOWS.open("w", encoding="ascii", newline="\n") as output:
        print(json.dumps(windows, indent=2), file=output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="local copy of the pinned gutenberg.zip")
    rebuild(parser.parse_args().archive)
