"""Check ordinary and KRYPTOS alphabets without cycle filtering or packed joins."""

import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from periods import ALPHABETS, DEFAULT_INPUT, read_cribs


def main():
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    first = {}
    repeats = []
    for position, plain in cribs:
        letter = ciphertext[position - 1]
        if letter in first:
            earlier, previous = first[letter]
            repeats.append((earlier, position - 1, previous, plain))
        else:
            first[letter] = position - 1, plain
    lines = [f'{len(ciphertext)} {len(repeats)} {len(ALPHABETS)}']
    lines.extend(f'{earlier} {later}' for earlier, later, _, _ in repeats)
    for alphabet in ALPHABETS.values():
        lines.append(' '.join(str((alphabet.index(later) - alphabet.index(earlier)) % 26)
                              for _, _, earlier, later in repeats))
    source = Path(__file__).with_suffix('.cpp')
    with TemporaryDirectory(prefix='k4-alphabet-audit-') as directory:
        executable = Path(directory) / 'audit'
        subprocess.run(['g++', '-O3', '-std=c++17', str(source), '-o', str(executable)], check=True)
        result = subprocess.run([str(executable)], input='\n'.join(lines) + '\n', text=True,
                                capture_output=True, check=True)
    record = json.loads(result.stdout)
    print('Distinct full carry vectors:', record['patterns'])
    print('Alphabet, rejected modulo 2, rejected modulo 13 after passing 2, consistent')
    for name, counts in zip(ALPHABETS, record['counts']):
        print(name, *counts)


if __name__ == '__main__':
    main()
