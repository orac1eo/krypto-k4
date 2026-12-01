"""Test repeating-key substitutions against aligned plaintext, modulo 26.

Run `python3 experiments/periods.py` to classify all candidate periods. Add
`--period 8` to see which crib letters force incompatible key values.

For Vigenère, K = C - P. For variant Beaufort, K = P - C, which negates
each key value and preserves all equality constraints. For Beaufort, K = C + P.
Plaintext and ciphertext indices may come from different alphabets.
"""

import argparse
import json
from itertools import groupby, product
from pathlib import Path
from string import ascii_uppercase


DEFAULT_INPUT = Path(__file__).resolve().parents[1] / "data" / "k4.json"
ALPHABETS = {
    "A-Z": ascii_uppercase,
    "KRYPTOS": "".join(dict.fromkeys("KRYPTOS" + ascii_uppercase)),
}


def read_cribs(path):
    record = json.loads(path.read_text(encoding="utf-8"))
    ciphertext = record["ciphertext"]
    if not ciphertext or any(c not in ascii_uppercase for c in ciphertext):
        raise ValueError("Ciphertext must consist of uppercase letters A through Z")

    plaintext = {}
    for crib in record["cribs"]:
        start, text = crib["start"], crib["text"]
        if not text or start < 1 or start + len(text) - 1 > len(ciphertext):
            raise ValueError(f"Invalid crib span at position {start}")
        for position, letter in enumerate(text, start):
            previous = plaintext.setdefault(position, letter)
            if letter not in ascii_uppercase or previous != letter:
                raise ValueError(f"Invalid or conflicting plaintext at position {position}")
    return ciphertext, sorted(plaintext.items())


def classify(key_values, period):
    """Return the verdict and first pair of contradictory one-based positions."""
    first = {}
    for position, value in key_values:
        residue = (position - 1) % period
        earlier, required = first.setdefault(residue, (position, value))
        if required != value:
            return "excluded", f"positions {earlier} and {position} require {required} and {value}"
    if len(first) == len(key_values):
        return "no repeated residue", ""
    return "compatible with a repeated residue", ""


def ranges(numbers):
    spans = []
    for _, group in groupby(enumerate(numbers), key=lambda pair: pair[1] - pair[0]):
        run = [number for _, number in group]
        spans.append(str(run[0]) if len(run) == 1 else f"{run[0]}-{run[-1]}")
    return ", ".join(spans) or "none"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--period", type=int, help="show the verdict for one period")
    args = parser.parse_args()
    ciphertext, cribs = read_cribs(args.input)
    if args.period is not None and not 1 <= args.period <= len(ciphertext):
        parser.error(f"--period must be between 1 and {len(ciphertext)}")
    periods = [args.period] if args.period else range(1, len(ciphertext) + 1)

    for plain_name, cipher_name in product(ALPHABETS, repeat=2):
        for formula, sign in [("C-P", -1), ("C+P", 1)]:
            key_values = []
            for position, letter in cribs:
                plain = ALPHABETS[plain_name].index(letter)
                cipher = ALPHABETS[cipher_name].index(ciphertext[position - 1])
                key_values.append((position, (cipher + sign * plain) % 26))
            print(f"Plaintext {plain_name}, ciphertext {cipher_name}, key {formula}")
            by_verdict = {
                "excluded": [],
                "compatible with a repeated residue": [],
                "no repeated residue": [],
            }
            for period in periods:
                verdict, witness = classify(key_values, period)
                by_verdict[verdict].append(period)
                if args.period:
                    detail = f" ({witness})" if witness else ""
                    print(f"  {period}: {verdict}{detail}")
            if not args.period:
                for verdict, group in by_verdict.items():
                    print(f"  {verdict}: {ranges(group)}")


if __name__ == "__main__":
    main()
