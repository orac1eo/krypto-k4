"""Literal relaxation checks with positive and signed random score tables."""

from itertools import product
from pathlib import Path
from random import Random
from shutil import which
from tempfile import TemporaryDirectory
import unittest

from period24_keyword_completion import prepare, run_factors
from period26_ranges import context
from period26_shared_bound import locate
from period26_unary_bound import run_cases
from periodic_keyword_alphabets import recover


def word_index(letters):
    value = 0
    for letter in letters:
        value = 26*value+letter
    return value


def literal_relaxation(weights, base, changed, starts):
    """Enumerate omitted physical letters, independently of the native table."""
    changes = {position: (variable, letters) for position, variable, letters in changed}
    bounds = []
    for priority in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        constant, factors = 0, [[0]*26 for _ in range(3)]
        for start in starts:
            present = {changes[p][0] for p in range(start, start+4) if p in changes}
            if not present:
                constant += weights[word_index(base[start:start+4])]
                continue
            retained = next(variable for variable in priority if variable in present)
            for key_value in range(26):
                choices = []
                for p in range(start, start+4):
                    if p not in changes:
                        choices.append([base[p]])
                    elif changes[p][0] == retained:
                        choices.append([changes[p][1][key_value]])
                    else:
                        choices.append(range(26))
                factors[retained][key_value] += max(weights[word_index(letters)] for letters in product(*choices))
        bounds.append(constant+sum(max(factor) for factor in factors))
    return min(bounds)


def literal_exact_factors(weights, base, changed, starts):
    changes = {position: (variable, letters) for position, variable, letters in changed}
    factors = []
    for start in starts:
        variables = sorted({changes[p][0] for p in range(start, start+4) if p in changes})
        values = []
        for assignment in product(range(26), repeat=len(variables)):
            key = dict(zip(variables, assignment))
            letters = [base[p] if p not in changes else changes[p][1][key[changes[p][0]]]
                       for p in range(start, start+4)]
            values.append(weights[word_index(letters)])
        factors.append((variables[0] if variables else 0, len(variables), values))
    return factors


@unittest.skipUnless(which('g++'), 'g++ unavailable')
class UnaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = TemporaryDirectory(prefix='k4-unary-tests-')
        cls.ctx = context(cls.directory.name)
        _, left, right = locate(0, cls.ctx['groups'], cls.ctx['ends'])
        plain, cipher = cls.ctx['alphabets'][left], cls.ctx['alphabets'][right]
        recovered = recover(cls.ctx['ciphertext'], cls.ctx['cribs'], plain, cipher, 26)
        cls.seed = dict(ordinal=0, plaintext_id=left, ciphertext_id=right, assignment_index=0, score=0)
        cls.reading = recovered['reading']
        job = dict(ciphertext=cls.ctx['ciphertext'], cribs=cls.ctx['cribs'], plain_alphabet=plain,
                   cipher_alphabet=cipher, key_mask=recovered['key_mask'])
        _, cls.base, cls.changes = prepare(job)
        known = {p-1 for p, _ in cls.ctx['cribs']}
        cls.starts = [i for i in range(94) if any(j not in known for j in range(i, i+4))]
        cls.suffix = cls.ctx['input_path'].read_text().split('\n', 1)[1]

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def compare(self, weights, direct_relax=True):
        path = Path(self.directory.name)/'custom-input.txt'
        path.write_text(' '.join(map(str, weights))+'\n'+self.suffix)
        score = sum(weights[word_index([ord(c)-65 for c in self.reading[i:i+4]])] for i in self.starts)
        seed = dict(self.seed, score=score)
        row = run_cases(self.ctx, [0], seed, 'inspect', self.directory.name, path)['inspections'][0]
        exact = run_factors([(26, 3, literal_exact_factors(weights, self.base, self.changes, self.starts))])[0]
        self.assertEqual((row['score'], row['assignment_index']), tuple(exact[:2]))
        self.assertLessEqual(row['score'], row['unary_bound'])
        self.assertLessEqual(row['unary_bound'], row['old_bound'])
        if direct_relax:
            self.assertEqual(row['unary_bound'], literal_relaxation(weights, self.base, self.changes, self.starts))
        return row, seed, path

    def test_constant_positive_scores_and_same_parent_assignment_tie(self):
        row, seed, path = self.compare([7]*26**4, direct_relax=False)
        self.assertEqual((row['score'], row['unary_bound'], row['assignment_index']), (76*7, 76*7, 0))
        later_assignment = dict(seed, assignment_index=1234)
        result = run_cases(self.ctx, [0], later_assignment, 'unary', self.directory.name, path)
        self.assertEqual(result['assignment_index'], 0)
        self.assertEqual(result['completed'], 1)

    def test_random_positive_table_against_literal_relaxation(self):
        rng = Random(65013)
        self.compare([rng.randrange(1, 101) for _ in range(26**4)])

    def test_random_signed_table_against_literal_relaxation(self):
        rng = Random(65014)
        self.compare([rng.randrange(-100, 101) for _ in range(26**4)])


if __name__ == '__main__':
    unittest.main()
