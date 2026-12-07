"""Align explicit photographic readings without filling unobserved letters."""

import argparse
import hashlib
import json
from pathlib import Path


DATA = Path(__file__).resolve().parents[1] / 'data'


def collate(reference, observations):
    masks = {name: ['?'] * len(reference) for name in ('upper', 'lower')}
    records = []
    for observation in observations:
        letters = observation['transcribed_letters']
        if not letters or any(c not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' for c in letters):
            raise ValueError('A transcription must contain explicit uppercase letters only')
        starts = [i for i in range(len(reference) - len(letters) + 1)
                  if reference[i:i + len(letters)] == letters]
        records.append({'id': observation['id'], 'copy': observation['copy'],
                        'matching_starts': [i + 1 for i in starts],
                        'letters': len(letters)})
        if len(starts) == 1:
            mask = masks[observation['copy']]
            for i, letter in enumerate(letters, starts[0]):
                if mask[i] not in ('?', letter):
                    raise ValueError('Conflicting aligned observations')
                mask[i] = letter
    return {'alignment': records, 'copies': {
        name: {'observed_letters': len(mask) - mask.count('?'),
               'unobserved_positions': [i + 1 for i, c in enumerate(mask) if c == '?'],
               'observed_mask': ''.join(mask)} for name, mask in masks.items()},
        'unresolved_observations': [r['id'] for r in records if len(r['matching_starts']) != 1]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--images', type=Path, help='Verify downloaded image bytes in this directory')
    args = parser.parse_args()
    fixture = DATA / 'antipodes-collation.json'
    record = json.loads(fixture.read_text())
    reference = json.loads((DATA / 'k4.json').read_text())['ciphertext']
    if args.images:
        for asset in record['assets']:
            path = args.images / (asset['id'] + '.jpg')
            if hashlib.sha256(path.read_bytes()).hexdigest() != asset['sha256']:
                raise ValueError('Image digest differs: ' + asset['id'])
    result = collate(reference, record['observations'])
    result['observations_sha256'] = hashlib.sha256(fixture.read_bytes()).hexdigest()
    result['reference_ciphertext_sha256'] = hashlib.sha256(reference.encode()).hexdigest()
    result['scope'] = 'Unblinded visual substrings aligned to the existing reference; question marks remain unobserved.'
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
