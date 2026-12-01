import unittest

from gromark import chain
from periods import DEFAULT_INPUT, read_cribs
from primer_index import PRIMERS, PrimerIndex, numbers, primer_digits


class PrimerIndexTests(unittest.TestCase):
    def test_crib_prefilter_against_scalar_digit_streams(self):
        text, cribs = read_cribs(DEFAULT_INPUT)
        ix = [pos - 1 for pos, _ in cribs]
        plain = "".join(ch for _, ch in cribs)
        cipher = "".join(text[i] for i in ix)
        comparisons = [(i, j, p == q and c == d)
                       for k, (i, p, c) in enumerate(zip(ix, plain, cipher))
                       for j, q, d in zip(ix[k + 1:], plain[k + 1:], cipher[k + 1:])
                       if p == q or c == d]
        expected = []
        for number in range(PRIMERS):
            digits = chain(primer_digits(number), ix[-1] + 1)
            if all((digits[i] == digits[j]) == same for i, j, same in comparisons):
                expected.append(number)
        index = PrimerIndex(len(text))
        self.assertEqual(list(numbers(index.prefilter(plain, cipher, ix))), expected)
