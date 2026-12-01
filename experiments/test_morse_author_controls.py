"""Check crib insertion, passage boundaries and the exact permutation test."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from morse_author_controls import museum_answers, summarize


class AuthorControlTests(unittest.TestCase):
    def test_same_inventory_can_fail_a_permutation(self):
        tape, cipher, cribs = "___.-", "AABQR", [(1, "M")]
        result = summarize(["PMNXY", "PNMXY"], tape, cipher, cribs)
        self.assertEqual(result["windows"], 2)
        self.assertEqual(result["exact"], 2)
        self.assertEqual(result["compatible"], 1)
        self.assertEqual(result["exact_windows"], [(1, 0, 0, None), (2, 0, 2, (1, 2))])
        self.assertEqual(summarize(["PM", "NXY"], tape, cipher, cribs)["windows"], 0)

    def test_museum_turns_omit_interviewer_and_editor(self):
        markup = (
            '<h3>Transcript:</h3><div><p><strong>Kelly:</strong> First?</p>'
            '<p>Sanborn: This is</p><p>[Editor: clarification] one answer.</p>'
            '<p>Kelly: Second?</p><p>Sanborn: Number two.</p></div><p>Footer</p>'
        )
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "transcript.html"
            path.write_text(markup, encoding="utf8")
            self.assertEqual(museum_answers(path), ["THISISONEANSWER", "NUMBERTWO"])


if __name__ == "__main__":
    unittest.main()
