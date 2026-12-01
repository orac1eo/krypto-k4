"""Fit ungapped plaintext and ciphertext autokeys with unrestricted primers."""

from collections import Counter
from dataclasses import dataclass
from itertools import combinations, permutations, product

from periods import ALPHABETS, DEFAULT_INPUT, ranges, read_cribs


# C = plain_sign * P + key_sign * K (mod 26).
FORMS = {"Vigenere": (1, 1), "Beaufort": (-1, 1), "variant Beaufort": (1, -1)}


@dataclass(frozen=True)
class Autokey:
    plain: str
    cipher: str
    feedback: str
    form: str
    source: str
    lag: int

    def extend(self, ciphertext, anchors):
        """Return every forced letter, or None if the one-based anchors conflict."""
        plain_sign, key_sign = FORMS[self.form]
        if self.lag < 1:
            raise ValueError("The primer must contain at least one letter")

        def following(i, previous):
            key = self.feedback.index(previous)
            value = plain_sign * (self.cipher.index(ciphertext[i]) - key_sign * key)
            return self.plain[value % 26]

        fixed = {}
        if self.source == "ciphertext":
            for i in range(self.lag, len(ciphertext)):
                fixed[i] = following(i, ciphertext[i - self.lag])
        elif self.source != "plaintext":
            raise ValueError("Unknown feedback source")

        for pos, letter in anchors:
            i = pos - 1
            if i in fixed:
                if fixed[i] != letter:
                    return None
                continue
            fixed[i] = letter
            if self.source == "plaintext":
                # One known letter fixes its whole chain, including positions
                # before the clue. Each slide along a chain is a permutation.
                for j in range(i, self.lag - 1, -self.lag):
                    value = self.cipher.index(ciphertext[j]) - plain_sign * self.plain.index(fixed[j])
                    fixed[j - self.lag] = self.feedback[(key_sign * value) % 26]
                for j in range(i + self.lag, len(ciphertext), self.lag):
                    fixed[j] = following(j, fixed[j - self.lag])
        return {i + 1: letter for i, letter in fixed.items()}


def evaluate(model, ciphertext, first, second):
    fixed = model.extend(ciphertext, first)
    if fixed is None:
        return "training conflict", 0
    predicted = sum(pos in fixed for pos, _ in second)
    if any(pos in fixed and fixed[pos] != letter for pos, letter in second):
        return "holdout conflict", predicted
    if model.extend(ciphertext, first + second) is None:
        return "holdout internal conflict", predicted
    return "compatible", predicted


def table_witnesses(ciphertext, cribs, source, lag):
    """Find contradictions among observed (plaintext, feedback, ciphertext) triples.

    In a function two equal inputs determine one output. In a Latin square
    any two equal coordinates determine the third. Unobserved feedback
    letters impose additional constraints that this pair test does not use.
    """
    known = dict(cribs)
    triples = []
    for pos, p in cribs:
        if pos <= lag:
            continue
        k = known.get(pos - lag) if source == "plaintext" else ciphertext[pos - lag - 1]
        if k is not None:
            triples.append((pos, p, k, ciphertext[pos - 1]))
    repeated_input = latin = None
    for left, right in combinations(triples, 2):
        _, p, k, c = left
        _, q, h, d = right
        if sum((p == q, k == h, c == d)) == 2:
            if latin is None:
                latin = (left, right)
            if p == q and k == h:
                repeated_input = (left, right)
                break
    return repeated_input, latin


def length_26_control(ciphertext):
    """Shuffle the two cipher positions in the only shared holdout chain.

    Positions 22, 48 and 74 lie on one plaintext-feedback chain. Each
    candidate maps E through the two sampled letters to a single prediction.
    Enumerating the ordered draws accounts for the dependence among labels.
    """
    pairs = Counter(permutations(ciphertext, 2))
    models = [
        Autokey(plain, cipher, feedback, form, "plaintext", 1)
        for plain, cipher, feedback, form in product(
            ALPHABETS.values(), ALPHABETS.values(), ALPHABETS.values(), FORMS
        )
    ]
    any_fit = 0
    for (middle, last), frequency in pairs.items():
        # Renumber 22, 48, 74 to 1, 2, 3. The first ciphertext symbol is in
        # the unknown primer and plays no role once E at its position is known.
        chain = "A" + middle + last
        if any(model.extend(chain, [(1, "E")])[3] == "K" for model in models):
            any_fit += frequency
    return any_fit, sum(pairs.values())


def main():
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    cut = next(i for i in range(1, len(cribs)) if cribs[i][0] != cribs[i - 1][0] + 1)
    first, second = cribs[:cut], cribs[cut:]
    for source in ("plaintext", "ciphertext"):
        repeated_input = []
        latin = []
        for lag in range(1, len(ciphertext) + 1):
            any_table, latin_table = table_witnesses(ciphertext, cribs, source, lag)
            if any_table:
                repeated_input.append(lag)
            if latin_table:
                latin.append(lag)
        counts = Counter()
        compatible = set()
        informative = Counter()
        witnesses = []
        excluded = set(range(1, len(ciphertext) + 1))
        for lag in range(1, len(ciphertext) + 1):
            for plain, cipher, feedback, form in product(ALPHABETS, ALPHABETS, ALPHABETS, FORMS):
                model = Autokey(ALPHABETS[plain], ALPHABETS[cipher], ALPHABETS[feedback],
                                form, source, lag)
                verdict, predicted = evaluate(model, ciphertext, first, second)
                counts[verdict] += 1
                if verdict == "compatible":
                    excluded.discard(lag)
                    compatible.add(lag)
                    informative[lag, predicted] += 1
                    if predicted:
                        fixed = model.extend(ciphertext, first)
                        hits = [pos for pos, _ in second if pos in fixed]
                        witnesses.append((lag, plain, cipher, feedback, form, hits))
        print(source, "feedback")
        print("  Repeated-input contradictions at lags:", ranges(repeated_input))
        print("  Latin-square contradictions at lags:", ranges(latin))
        print("  label counts:", dict(counts))
        print("  all labels excluded at lengths:", ranges(sorted(excluded)))
        print("  surviving lengths:", ranges(sorted(compatible)))
        print("  tested survivors (length, holdout predictions, labels):",
              [(lag, n, count) for (lag, n), count in sorted(informative.items()) if n])
        for witness in witnesses:
            print("  length, alphabets (P,C,K), form, predicted positions:", witness)
        print("  unchecked holdout survivors:", sum(v for (_, n), v in informative.items() if n == 0))
    successes, total = length_26_control(ciphertext)
    print(f"  Length-26 plaintext feedback, shuffled draws with a fit: {successes}/{total}")


if __name__ == "__main__":
    main()
