"""Join keyword alphabets against two-carry wheel constraints without pair enumeration."""

from collections import defaultdict
import json

from english_model import DATA
from periods import ALPHABETS, DEFAULT_INPUT, read_cribs
from two_carry_wheels import scan


CLUES = ('', 'KRYPTOS', 'PALIMPSEST', 'ABSCISSA', 'BERLIN', 'CLOCK',
         'BERLINCLOCK', 'EAST', 'NORTH', 'EASTNORTHEAST')


def catalogue(words):
    result = {}
    for keyword in sorted(set(words) | set(CLUES)):
        for name, base in ALPHABETS.items():
            alphabet = ''.join(dict.fromkeys(keyword + base))
            for reverse in (False, True):
                value = alphabet[::-1] if reverse else alphabet
                result.setdefault(value, (keyword, name, reverse))
    return result


def join(ciphertext, cribs, schedules, alphabets):
    observations = [(i-1, p, ciphertext[i-1]) for i, p in cribs]
    representatives = {}
    repeats = []
    for j, (_, _, cipher) in enumerate(observations):
        if cipher in representatives:
            repeats.append((representatives[cipher], j))
        else:
            representatives[cipher] = j
    reference_rows = list(representatives.values())
    plain_index = defaultdict(list)
    cipher_index = defaultdict(list)
    ranks = {alphabet: {c: i for i, c in enumerate(alphabet)} for alphabet in alphabets}
    for alphabet, rank in ranks.items():
        vector = tuple((rank[observations[j][1]] - rank[observations[i][1]]) % 26 for i, j in repeats)
        plain_index[vector].append(alphabet)
        values = [rank[observations[i][2]] for i in reference_rows]
        cipher_index[tuple((v-values[0]) % 26 for v in values)].append(alphabet)
    first_matches = 0
    witnesses = []
    for setting in schedules:
        q, r, a, b, d = setting
        shifts = [(a*i + b*(i//q) + d*(i//r)) % 26 for i, _, _ in observations]
        vector = tuple((shifts[i]-shifts[j]) % 26 for i, j in repeats)
        for plain in plain_index.get(vector, ()):
            first_matches += 1
            values = [(ranks[plain][observations[i][1]] + shifts[i]) % 26 for i in reference_rows]
            normalized = tuple((v-values[0]) % 26 for v in values)
            for cipher in cipher_index.get(normalized, ()):
                constant = (ranks[cipher][observations[reference_rows[0]][2]] - values[0]) % 26
                if any((ranks[plain][p] + k + constant) % 26 != ranks[cipher][c]
                       for (_, p, c), k in zip(observations, shifts)):
                    raise AssertionError('Joined alphabet pair violates a crib equation')
                text = ''.join(plain[(ranks[cipher][c] - a*i - b*(i//q) - d*(i//r) - constant) % 26]
                               for i, c in enumerate(ciphertext))
                encrypted = ''.join(cipher[(ranks[plain][p] + a*i + b*(i//q) + d*(i//r) + constant) % 26]
                                    for i, p in enumerate(text))
                if encrypted != ciphertext:
                    raise AssertionError('Joined reading failed full re-encryption')
                witnesses.append({'setting': setting, 'constant': constant,
                                  'plain_alphabet': plain, 'cipher_alphabet': cipher, 'reading': text})
    return {'repeat_constraints': len(repeats), 'distinct_cipher_letters': len(reference_rows),
            'plain_signature_count': len(plain_index), 'cipher_signature_count': len(cipher_index),
            'first_join_matches': first_matches, 'second_join_matches': len(witnesses),
            'witnesses': witnesses}


def main():
    words = json.loads((DATA / 'english-words.json').read_text())['counts']
    alphabets = catalogue(words)
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    _, schedules = scan(ciphertext, cribs)
    result = join(ciphertext, cribs, schedules, alphabets)
    result.update(training_words=len(words), keyword_entries=len(set(words) | set(CLUES)),
                  distinct_alphabets=len(alphabets), labelled_schedules=len(schedules),
                  combinations_including_constant=len(schedules) * len(alphabets)**2 * 26)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
