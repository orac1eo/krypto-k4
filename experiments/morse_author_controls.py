"""Compare a fixed K4 Morse schedule with attributed samples of Sanborn's language."""

import argparse
import hashlib
import html
import json
import re
from collections import Counter
from itertools import groupby
from pathlib import Path
from zipfile import ZipFile

from english_model import ARCHIVE_SHA256, HELD_OUT, archive_letters
from language_controls import overlay
from morse_k3_recovery import k3_windows, window_inventories
from morse_selectors import STATES, conflict_edges
from periods import DEFAULT_INPUT, read_cribs


PASSAGE_SHA256 = {
    "k2": "cb5420f5cd5e8def287353d8522a79bb066a76c083746d56f4fed85e23a5a165",
    "abc": "2d1973aba3e58c63bb2555eee98cf70be586c75d077a4202a3139f0758f518d3",
    "aps": "274bcfe66850b5094641682e41f8202eb1bb7720d11c9bfb7ce2a6ff0c7aa2bc",
    "rhizome": "395aefb0b1ee76b660bcb9c696daeceb217b074d09fb7eeb063d74d8b07374eb",
    "museum": "db17dde4e148248548df609cb243c673eb6e2f677f93fba45581f11b67de6eea",
}


def letters(text):
    return re.sub("[^A-Z]", "", text.upper())


def corrected_k2(path):
    page = path.read_bytes().decode("latin-1")
    answer = page.split("Which makes the complete answer to K2:", 1)[1]
    paragraph = re.search(r"<p>(.*?)</blockquote>", answer, re.S).group(1)
    return [letters(paragraph)]


def abc_answers(path):
    from pypdf import PdfReader

    runs = []

    def collect(text, cm, tm, font, size):
        if text.strip():
            runs.append(("Bold" in font["/BaseFont"], text.strip()))

    for page in PdfReader(path).pages:
        page.extract_text(visitor_text=collect)

    answers = []
    answer = []
    started = False
    for bold, group in groupby(runs, key=lambda run: run[0]):
        text = " ".join(value for _, value in group)
        # Martin's questions are bold. Three bold words are emphasis within responses.
        if bold and text not in {"another", "some", "love"}:
            if answer:
                answers.append(letters(" ".join(answer)))
                answer = []
            started = True
        elif started:
            text = re.sub(r'\(noise in background, "Hold a sec"\)', "", text)
            answer.append(text.partition("http://www.elonka.com/kryptos")[0])
    if answer:
        answers.append(letters(" ".join(answer)))
    return answers


def aps_abstract(path):
    # The archived abstract displays literal TeX font commands around artwork titles.
    text = re.sub(r"\\textit\{([^}]*)\}", r"\1", path.read_text(encoding="utf8"))
    return [letters(text)]


def rhizome_passages(path):
    from pypdf import PdfReader

    pages = [p.extract_text().replace("RHIZOME AT THE NEW MUSEUM", "")
             for p in PdfReader(path).pages]
    first = pages[1][pages[1].index("Prior to the Kryptos commission"):]
    return [letters(first), letters(" ".join(pages[3:5])), letters(" ".join(pages[6:9]))]


def museum_answers(path):
    page = path.read_text(encoding="utf8")
    section = page.split("<h3>Transcript:</h3>", 1)[1].split("</div>", 1)[0]
    answers = []
    speaker = None
    for paragraph in re.findall(r"<p\b[^>]*>(.*?)</p>", section, re.S):
        text = html.unescape(re.sub(r"<[^>]+>", "", paragraph)).strip()
        if text.startswith(("Kelly:", "Sanborn:")):
            speaker, text = text.split(":", 1)
            if speaker == "Sanborn":
                answers.append([])
        if speaker == "Sanborn":
            answers[-1].append(re.sub(r"\[[^\]]*\]", "", text))
    return [letters(" ".join(turn)) for turn in answers]


def summarize(passages, tape, ciphertext, cribs):
    target = tuple(len({c for s, c in zip(tape, ciphertext) if s == state}) for state in STATES)
    inventory = Counter()
    exact_windows = []
    compatible = 0
    for part, passage in enumerate(passages, 1):
        for start, counts in enumerate(window_inventories(passage, tape, cribs)):
            inventory[counts] += 1
            if counts == target:
                sample = overlay(passage[start:start + len(tape)], cribs)
                conflicts = [(i + 1, j + 1) for i, j in conflict_edges(zip(sample, ciphertext))
                             if tape[i] == tape[j]]
                compatible += not conflicts
                exact_windows.append((part, start, len(conflicts), conflicts[0] if conflicts else None))
    return {
        "passages": len(passages),
        "letters": sum(map(len, passages)),
        "windows": sum(inventory.values()),
        "disjoint_windows": sum(len(p) // len(tape) for p in passages),
        "max_sum": max(map(sum, inventory), default=None),
        "min_l1": min((sum(abs(a - b) for a, b in zip(counts, target))
                       for counts in inventory), default=None),
        "sum_at_least": sum(n for counts, n in inventory.items() if sum(counts) >= sum(target)),
        "each_at_least": sum(n for counts, n in inventory.items()
                             if all(a >= b for a, b in zip(counts, target))),
        "exact": inventory[target],
        "compatible": compatible,
        "exact_windows": exact_windows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = [
        ("k2", corrected_k2, "Kryptos Group correction HTML"),
        ("abc", abc_answers, "1991 ABC interview transcript PDF"),
        ("aps", aps_abstract, "plain text of the five-paragraph APS abstract"),
        ("rhizome", rhizome_passages, "2012 Rhizome email interview PDF"),
        ("museum", museum_answers, "2017 Atomic Heritage Foundation interview HTML"),
    ]
    for name, _, description in inputs:
        parser.add_argument("--" + name, type=Path, help=description)
    parser.add_argument("--books", type=Path, help="Stage 5 pinned Gutenberg archive")
    args = parser.parse_args()
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    (direction, offset, tape), = k3_windows(ciphertext, cribs)
    if (direction, offset) != ("reverse", 2143):
        raise ValueError("The K3 placement differs from the Stage 9 placement")

    def report(name, passages):
        digest = hashlib.sha256("\n".join(passages).encode("ascii")).hexdigest()
        if name in PASSAGE_SHA256 and digest != PASSAGE_SHA256[name]:
            raise ValueError(f"{name} passage text or boundaries differ from the recorded edition")
        print(name, digest, json.dumps(summarize(passages, tape, ciphertext, cribs)))

    k3 = json.loads(DEFAULT_INPUT.with_name("k3.json").read_text())["plaintext"]
    report("K3", [k3])
    for name, extract, _ in inputs:
        path = getattr(args, name)
        if path:
            report(name, extract(path))
    if args.books:
        if hashlib.sha256(args.books.read_bytes()).hexdigest() != ARCHIVE_SHA256:
            raise ValueError("Unexpected Gutenberg archive SHA-256")
        with ZipFile(args.books) as archive:
            for work in HELD_OUT:
                report(work, [archive_letters(archive, work).decode("ascii")])


if __name__ == "__main__":
    main()
