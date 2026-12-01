"""Reproduce the two worksheet transpositions on the 336 letters of K3."""

import json
from pathlib import Path


def column_route(length, width):
    """Return input offsets in reading order, starting at the first column's foot.

    Fill rows from left to right. Read each occupied column bottom to top,
    moving to the right between columns. For a partial last row, skip empty
    cells. Both historical K3 worksheets have full rows.
    """
    if length < 0 or width < 1:
        raise ValueError("length must be nonnegative and width must be positive")
    route = []
    for column in range(min(width, length)):
        route.extend(reversed(range(column, length, width)))
    return route


def encrypt(plaintext):
    """Apply the two complete K3 worksheets in their documented order."""
    if len(plaintext) != 336:
        raise ValueError("The K3 worksheets each hold exactly 336 letters")
    text = plaintext
    for width in (42, 14):
        text = "".join(text[i] for i in column_route(len(text), width))
    return text


def main():
    path = Path(__file__).resolve().parents[1] / "data" / "k3.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    if encrypt(record["plaintext"]) != record["ciphertext"]:
        raise SystemExit("K3 worksheet output differs from the reference inscription")
    print("K3: both worksheets reproduce all 336 ciphertext letters.")


if __name__ == "__main__":
    main()
