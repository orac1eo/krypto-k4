"""Independent original-equation brute force and saved-parent checks."""

from itertools import product
import json
from random import Random
import unittest

from english_model import DATA
from fourgram_model import score
from period24_keyword_completion import run_jobs
from periods import DEFAULT_INPUT, read_cribs
from progressive23_completion import corrected_job, encode, verify_original


class Progressive23Tests(unittest.TestCase):
    def test_two_free_values_against_literal_original_equation(self):
        rng = Random(73099)
        letters = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
        rng.shuffle(letters)
        plain = ''.join(letters)
        rng.shuffle(letters)
        cipher = ''.join(letters)
        truth = next(iter(json.loads((DATA/'english-windows.json').read_text()).values()))
        key = [rng.randrange(26) for _ in range(23)]
        drift = 11
        ciphertext = ''.join(cipher[(plain.index(c)+key[i%23]+drift*(i//23))%26] for i, c in enumerate(truth))
        _, layout = read_cribs(DEFAULT_INPUT)
        cribs = [(i, truth[i-1]) for i, _ in layout]
        job = corrected_job(ciphertext, cribs, plain, cipher, drift)
        for phase in range(11, 15):
            job['key_mask'][phase] = key[phase]
        expected = []
        for a, b in product(range(26), repeat=2):
            candidate = key.copy()
            candidate[15], candidate[16] = a, b
            reading = ''.join(plain[(cipher.index(c)-candidate[i%23]-drift*(i//23))%26]
                              for i, c in enumerate(ciphertext))
            expected.append((score(reading, {i-1 for i, _ in cribs}), a*26+b, reading))
        best = min(expected, key=lambda row: (-row[0], row[1]))
        actual, _ = run_jobs([job])
        self.assertEqual((actual[0]['score'], actual[0]['assignment_index'], actual[0]['reading']), best)
        verify_original(actual[0], ciphertext, cribs, plain, cipher, drift)

    def test_all_parent_outputs_and_planted_controls(self):
        artifact = json.loads((DATA/'progressive23-completion.json').read_text())
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        records = artifact['records']
        self.assertEqual(len(records), 80)
        identities = set()
        for index, row in enumerate(records):
            identity = (row['drift'], row['plaintext_id'], row['ciphertext_id'])
            self.assertNotIn(identity, identities)
            identities.add(identity)
            verify_original(row, ciphertext, cribs, row['plain_alphabet'], row['cipher_alphabet'], row['drift'])
            self.assertEqual(score(row['reading'], {i-1 for i, _ in cribs}), row['score'])
            self.assertLess(row['assignment_index'], 26**6)
            reverse = records[row['reverse_mate_parent']]
            parity = records[row['parity_mate_parent']]
            self.assertEqual(reverse['reverse_mate_parent'], index)
            self.assertEqual(reverse['score'], row['score'])
            self.assertEqual((parity['drift']-row['drift'])%26, 13)
            self.assertEqual(parity['plaintext_id'], row['plaintext_id'])
            self.assertEqual(parity['ciphertext_id'], row['ciphertext_id'])
        for control in artifact['controls']['trials']:
            self.assertEqual(encode(control['truth'], control['plain_alphabet'], control['cipher_alphabet'],
                                    control['planted_key'], control['drift']), control['ciphertext'])
            verify_original(control['result'], control['ciphertext'], control['cribs'], control['plain_alphabet'],
                            control['cipher_alphabet'], control['drift'])
            self.assertGreaterEqual(control['result']['score'], score(control['truth'], {i-1 for i, _ in control['cribs']}))


if __name__ == '__main__':
    unittest.main()
