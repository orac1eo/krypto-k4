"""Score unspaced text under a stationary unigram word renewal process."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
from random import Random
import re
from string import ascii_uppercase
from zipfile import ZipFile

from english_model import ARCHIVE_SHA256, DATA, TRAIN, heldout_windows
from periods import DEFAULT_INPUT, read_cribs


WORDS = DATA / 'english-words.json'


class LexicalModel:
    def __init__(self, counts, alphabet=ascii_uppercase, escape=0.01):
        if not counts or not 0 <= escape <= 1:
            raise ValueError('Expected word counts and a mixture weight between zero and one')
        if any(not word or count <= 0 or set(word) - set(alphabet) for word, count in counts.items()):
            raise ValueError('Words must be nonempty alphabet strings with positive counts')
        self.alphabet = alphabet
        self.escape = escape
        total = sum(counts.values())
        self.mean = sum(len(word) * count for word, count in counts.items()) / total
        self.stop = 1 / self.mean
        self.continue_word = 1 - self.stop
        self.words = {word: (1 - escape) * count / total for word, count in counts.items()}
        self.prefix = defaultdict(float)
        self.suffix = defaultdict(float)
        self.by_length = defaultdict(list)
        self.trie = {}
        for word, probability in self.words.items():
            node = self.trie
            for letter in word:
                node = node.setdefault(letter, {})
            node[None] = probability
            self.by_length[len(word)].append((word, probability))
            for length in range(1, len(word) + 1):
                self.prefix[word[:length]] += probability
                self.suffix[word[-length:]] += probability

    def probability(self, text):
        """Marginalize tokenization, the initial token offset, and final censoring."""
        if not text:
            return 1.0
        if set(text) - set(self.alphabet):
            raise ValueError('Text contains letters outside the model alphabet')
        size = len(text)
        uniform = [len(self.alphabet) ** -float(length) for length in range(size + 1)]
        escape_tail = [0.0] + [self.escape * self.continue_word ** (length - 1) * uniform[length]
                              for length in range(1, size + 1)]
        # At a token boundary, the final token may extend beyond the observation.
        boundary = [0.0] * size + [1.0]
        escape_continuation = 1.0
        alphabet_size = len(self.alphabet)
        for start in range(size - 1, -1, -1):
            if start < size - 1:
                escape_continuation = (self.stop * boundary[start + 1]
                                       + self.continue_word * escape_continuation / alphabet_size)
            value = self.prefix.get(text[start:], 0.0) + self.escape * escape_continuation / alphabet_size
            node = self.trie
            for end in range(start, size - 1):
                node = node.get(text[end])
                if node is None:
                    break
                value += node.get(None, 0.0) * boundary[end + 1]
            boundary[start] = value
        # A stationary observation weights every possible starting offset by p(word)/E[length].
        probability = sum((self.suffix.get(text[:length], 0.0) + escape_tail[length])
                          * boundary[length] for length in range(1, size + 1)) / self.mean
        # These terms contain no token boundary, including at the final observed letter.
        for length, words in self.by_length.items():
            if length > size:
                for word, mass in words:
                    for start in range(length - size):
                        if word[start:start + size] == text:
                            probability += mass / self.mean
        probability += self.escape * self.continue_word ** size * uniform[size] / (self.stop * self.mean)
        return probability

    def score(self, text):
        probability = self.probability(text)
        if probability == 0:
            return -math.inf
        return math.log(probability)


@lru_cache(maxsize=1)
def trained_model():
    record = json.loads(WORDS.read_text(encoding='ascii'))
    if record['archive_sha256'] != ARCHIVE_SHA256 or tuple(record['training_works']) != TRAIN:
        raise ValueError('Unexpected lexical training provenance')
    if record['escape_weight'] != 0.01:
        raise ValueError('Unexpected lexical escape weight')
    return LexicalModel(record['counts'])


def rebuild(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError('Unexpected archive SHA-256')
    counts = Counter()
    with ZipFile(path) as archive:
        for work in TRAIN:
            _, _, body = archive.read(f'gutenberg/{work}.txt').partition(b'\n')
            counts.update(token.decode('ascii') for token in re.findall(rb'[A-Z]+', body.upper()))
    record = {'archive_sha256': ARCHIVE_SHA256, 'training_works': list(TRAIN),
              'tokenization': 'uppercase ASCII letter runs, first line omitted',
              'escape_weight': 0.01, 'counts': dict(sorted(counts.items()))}
    WORDS.write_text(json.dumps(record, separators=(',', ':')) + '\n', encoding='ascii')
    trained_model.cache_clear()
    return len(counts), sum(counts.values())


def diagnostics():
    model = trained_model()
    source = json.loads((DATA / 'fourgram-recovery-readings.json').read_text())
    results = []
    for trial in source['trials']:
        truth_score = model.score(trial['truth'])
        for arm in trial['arms']:
            candidate = model.score(arm['reading'])
            results.append({'trial': trial['trial'], 'sample': trial['sample'], 'arm': arm['name'],
                            'exact': arm['reading'] == trial['truth'],
                            'fourgram_wrong_above_truth': arm['wrong_above_truth'],
                            'truth': truth_score, 'candidate': candidate,
                            'candidate_minus_truth': candidate - truth_score})
    _, cribs = read_cribs(DEFAULT_INPUT)
    known = {i - 1 for i, _ in cribs}
    hidden = [i for i in range(97) if i not in known]
    corruption = []
    for trial, (name, truth) in enumerate(list(heldout_windows().items())[4:]):
        rng = Random(19013 + trial)
        damaged = list(truth)
        position = rng.choice(hidden)
        damaged[position] = rng.choice([letter for letter in ascii_uppercase if letter != truth[position]])
        shuffled = list(truth)
        for target, source in zip(hidden, rng.sample(hidden, len(hidden))):
            shuffled[target] = truth[source]
        corruption.append({'sample': name, 'changed_position': position + 1,
                           'truth': model.score(truth), 'one_change': model.score(''.join(damaged)),
                           'hidden_shuffle': model.score(''.join(shuffled))})
    return {'model': 'stationary unigram word renewal', 'escape_weight': 0.01,
            'word_fixture_sha256': hashlib.sha256(WORDS.read_bytes()).hexdigest(),
            'comparison_source': 'data/fourgram-recovery-readings.json',
            'comparisons': results, 'corruption_controls': corruption}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path)
    parser.add_argument('--save', type=Path)
    args = parser.parse_args()
    if args.archive:
        print('Distinct words and token count:', *rebuild(args.archive))
    result = diagnostics()
    print(json.dumps(result, indent=2))
    if args.save:
        args.save.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
