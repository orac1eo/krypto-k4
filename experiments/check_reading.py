"""Check a proposed K4 plaintext under the two-alphabet, decimal Gromark rule."""

import argparse
from collections import Counter
from string import ascii_uppercase

from english_model import heldout_windows
from gromark_match import fitting_primers
from language_controls import controls, overlay
from periods import DEFAULT_INPUT, read_cribs
from primer_index import PrimerIndex


def check_reading(index, ciphertext, cribs, reading):
    """Return all fitting primers. A question mark leaves that position open."""
    if len(reading) != len(ciphertext) or any(ch not in ascii_uppercase + "?" for ch in reading):
        raise ValueError(f"Supply {len(ciphertext)} letters A–Z or question marks")
    for pos, ch in cribs:
        if reading[pos - 1] not in ("?", ch):
            raise ValueError(f"Reading contradicts the public crib at position {pos}")
    given = overlay(reading, cribs)
    positions = [i for i, ch in enumerate(given) if ch != "?"]
    plain = "".join(given[i] for i in positions)
    cipher = "".join(ciphertext[i] for i in positions)
    return list(fitting_primers(index, plain, cipher, positions))


def benchmark(index, text, cribs):
    bank = {name: overlay(passage, cribs) for name, passage in heldout_windows().items()}
    counts = Counter()
    for case in controls():
        if case.style != "K4 cribs":
            continue
        for name, reading in bank.items():
            # The test gets only the observations. The generator's primer
            # is revealed afterwards to check that filtration preserved it.
            fits = check_reading(index, case.ciphertext, cribs, reading)
            planted = case.arm == "English" and name == case.name
            if planted:
                original = int("".join(map(str, case.primer)))
                if original not in fits:
                    raise AssertionError("Search lost the generating primer")
            counts[case.arm, planted, len(fits)] += 1
    for (arm, planted, fits), count in sorted(counts.items()):
        print(arm, "planted" if planted else "distractor", f"{fits} fitting primers:", count)
    print("Candidate passages fitting the actual K4 ciphertext:",
          sum(bool(check_reading(index, text, cribs, reading)) for reading in bank.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--reading", help="97 uppercase letters or ? for unknown positions")
    group.add_argument("--controls", action="store_true", help="run the finite candidate test")
    args = parser.parse_args()
    text, cribs = read_cribs(DEFAULT_INPUT)
    index = PrimerIndex(len(text))
    if args.controls:
        benchmark(index, text, cribs)
    else:
        try:
            fits = check_reading(index, text, cribs, args.reading)
        except ValueError as error:
            parser.error(str(error))
        print(f"{len(fits)} compatible primers")
        if fits:
            print(" ".join(f"{primer:05d}" for primer in fits))


if __name__ == "__main__":
    main()
