import unittest
from itertools import product
from string import ascii_uppercase

from autokey import Autokey, FORMS, evaluate, table_witnesses
from periods import ALPHABETS


def decrypt(ciphertext, model, primer):
    stream = list(primer)
    plain = ""
    for i, c in enumerate(ciphertext):
        k = stream[i]
        n = model.cipher.index(c)
        if model.form == "Vigenere":
            p = n - k
        elif model.form == "Beaufort":
            p = k - n
        else:
            p = n + k
        char = model.plain[p % 26]
        plain += char
        stream.append(model.feedback.index(char if model.source == "plaintext" else c))
    return plain


class AutokeyTests(unittest.TestCase):
    def test_function_and_latin_table_witnesses(self):
        cribs = [(1, "A"), (2, "B"), (3, "A"), (4, "B")]
        pair, latin = table_witnesses("XYXZ", cribs, "plaintext", 1)
        self.assertEqual((pair[0][0], pair[1][0]), (2, 4))
        self.assertIsNotNone(latin)
        # For different inputs, an output collision in the same column
        # contradicts bijectivity in that column, but still defines a function.
        pair, latin = table_witnesses("XYXY", [(2, "A"), (4, "B")], "ciphertext", 1)
        self.assertIsNone(pair)
        self.assertIsNotNone(latin)

    def test_aca_worked_example(self):
        # First fourteen letters of the ACA Autokey example, with its six-letter primer.
        model = Autokey(ascii_uppercase, ascii_uppercase, ascii_uppercase, "Vigenere", "plaintext", 6)
        fixed = model.extend("IYMMYKHRIYWTBL", list(enumerate("THEAUT", 1)))
        self.assertEqual("".join(fixed[i] for i in range(1, 15)), "THEAUTOKEYCANB")

    def test_forced_letters_match_exhaustive_primers(self):
        text = "XBSQOBJ"
        for a, b, f, form, source in product(
            ALPHABETS.values(), ALPHABETS.values(), ALPHABETS.values(), FORMS,
            ("plaintext", "ciphertext")
        ):
            m = Autokey(a, b, f, form, source, 2)
            answers = [decrypt(text, m, key) for key in product(range(26), repeat=2)]
            clue = [(5, answers[0][4])]
            fits = [p for p in answers if p[4] == clue[0][1]]
            forced = {i: chars[0] for i, chars in enumerate(zip(*fits), 1) if len(set(chars)) == 1}
            with self.subTest(model=m):
                self.assertEqual(m.extend(text, clue), forced)
                wrong = ascii_uppercase[(ascii_uppercase.index(forced[7]) + 1) % 26]
                self.assertIsNone(m.extend(text, clue + [(7, wrong)]))

    def test_holdout_internal_conflict_without_predictions(self):
        model = Autokey(ascii_uppercase, ascii_uppercase, ascii_uppercase, "Vigenere", "plaintext", 4)
        self.assertEqual(evaluate(model, "AAAAAAA", [(1, "A")], [(2, "A"), (6, "B")]),
                         ("holdout internal conflict", 0))
