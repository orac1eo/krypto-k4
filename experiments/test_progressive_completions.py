"""Planted completion mechanics and exhaustive saved-result consistency."""

from collections import Counter
import json
from random import Random
import unittest

from english_model import DATA
from fourgram_model import fourgram_table
from periods import DEFAULT_INPUT, read_cribs
from progressive_completions import completions, rank_order


class CompletionTests(unittest.TestCase):
    def test_planted_known_alphabets(self):
        _, layout = read_cribs(DEFAULT_INPUT)
        rng = Random(70013)
        for period in (17, 18):
            for drift in (1, 13, 25):
                letters = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
                rng.shuffle(letters)
                plain = ''.join(letters)
                rng.shuffle(letters)
                cipher = ''.join(letters)
                truth = ''.join(rng.choice(plain) for _ in range(97))
                key = [rng.randrange(26) for _ in range(period)]
                ciphertext = ''.join(cipher[(plain.index(letter)+key[i%period]+drift*(i//period))%26]
                                     for i, letter in enumerate(truth))
                cribs = [(i, truth[i-1]) for i, _ in layout]
                rows = list(completions(ciphertext, cribs, plain, cipher, period, drift))
                self.assertEqual(len(rows), 1 if period == 17 else 26)
                matches = [row for row in rows if row['reading'] == truth]
                self.assertEqual(len(matches), 1)
                self.assertEqual(matches[0]['key'], key)
                self.assertEqual(matches[0]['assignment_index'], 0 if period == 17 else key[2])

    def test_saved_complete_scope_and_literal_scores(self):
        artifact = json.loads((DATA/'progressive-completions.json').read_text())
        records = artifact['records']
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        known = {i-1 for i, _ in cribs}
        starts = [i for i in range(94) if any(j not in known for j in range(i, i+4))]
        weights = fourgram_table()
        self.assertEqual(len(records), 7188)
        self.assertEqual(Counter(row['period'] for row in records), {17: 12, 18: 7176})
        self.assertEqual(records, sorted(records, key=rank_order))
        identities = set()
        parents = Counter()
        for row in records:
            parent = (row['period'], row['drift'], row['plaintext_id'], row['ciphertext_id'])
            parents[parent] += 1
            identity = (*parent, row['assignment_index'])
            self.assertNotIn(identity, identities)
            identities.add(identity)
            plain, cipher, reading = row['plain_alphabet'], row['cipher_alphabet'], row['reading']
            rebuilt = ''.join(cipher[(plain.index(c)+row['key'][i%row['period']]+row['drift']*(i//row['period']))%26]
                              for i, c in enumerate(reading))
            self.assertEqual(rebuilt, ciphertext)
            self.assertTrue(all(reading[i-1] == letter for i, letter in cribs))
            value = 0
            for start in starts:
                index = 0
                for letter in reading[start:start+4]:
                    index = 26*index+ord(letter)-65
                value += weights[index]
            self.assertEqual(value, row['score'])
        self.assertEqual(len(parents), 288)
        self.assertTrue(all(count == (1 if parent[0] == 17 else 26) for parent, count in parents.items()))


if __name__ == '__main__':
    unittest.main()
