"""Score stationary unspaced word-bigram streams with a geometric escape state."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import re
from string import ascii_uppercase
from zipfile import ZipFile

from english_model import ARCHIVE_SHA256, DATA, TRAIN
from lexical_model import WORDS


BIGRAMS = DATA / 'english-word-bigrams.json'


class BigramLexicalModel:
    def __init__(self, counts, bigrams, alphabet=ascii_uppercase, escape=0.01, backoff=0.1):
        if not counts or not 0 <= escape <= 1 or not 0 <= backoff <= 1:
            raise ValueError('Expected word counts and mixture weights between zero and one')
        if any(not word or count <= 0 or set(word) - set(alphabet) for word, count in counts.items()):
            raise ValueError('Invalid word counts')
        incoming, outgoing = Counter(), Counter()
        for (previous, word), count in bigrams.items():
            if previous not in counts or word not in counts or count <= 0:
                raise ValueError('Invalid bigram counts')
            incoming[word] += count
            outgoing[previous] += count
        if incoming != counts or outgoing != counts:
            raise ValueError('Bigram marginals must equal token counts on both sides')
        self.alphabet = alphabet
        self.escape = escape
        self.backoff = backoff
        total = sum(counts.values())
        self.frequency = {word: count / total for word, count in counts.items()}
        self.mean = sum(len(word) * count for word, count in counts.items()) / total
        self.stop = 1 / self.mean
        self.continuation = 1 - self.stop
        self.transitions = defaultdict(dict)
        for (previous, word), count in bigrams.items():
            self.transitions[previous][word] = count / counts[previous]
        self.prefixes = defaultdict(list)
        self.suffixes = defaultdict(list)
        self.by_length = defaultdict(list)
        self.trie = {}
        for word in counts:
            node = self.trie
            for letter in word:
                node = node.setdefault(letter, {})
            node[None] = word
            self.by_length[len(word)].append(word)
            for length in range(1, len(word) + 1):
                self.prefixes[word[:length]].append(word)
                self.suffixes[word[-length:]].append(word)

    def probability(self, text):
        if not text:
            return 1.0
        if set(text) - set(self.alphabet):
            raise ValueError('Text contains letters outside the alphabet')
        size = len(text)
        alphabet_size = len(self.alphabet)
        factor = (1 - self.escape) * (1 - self.backoff)
        base = [0.0] * size + [1.0]
        escaped = [0.0] * size + [1.0]
        word_values = [{} for _ in range(size + 1)]

        @lru_cache(maxsize=None)
        def future(start, previous):
            values, row = word_values[start], self.transitions[previous]
            if len(row) < len(values):
                conditional = sum(probability * values.get(word, 0.0) for word, probability in row.items())
            else:
                conditional = sum(value * row.get(word, 0.0) for word, value in values.items())
            return base[start] + factor * conditional

        escape_emission = 1 / alphabet_size
        for start in range(size - 1, -1, -1):
            if start < size - 1:
                escape_emission = (self.stop * escaped[start + 1]
                                   + self.continuation * escape_emission) / alphabet_size
            # A final known token may end at the window edge or continue past it.
            values = {word: 1.0 for word in self.prefixes.get(text[start:], ())}
            node = self.trie
            for end in range(start, size - 1):
                node = node.get(text[end])
                if node is None:
                    break
                word = node.get(None)
                if word is not None:
                    values[word] = future(end + 1, word)
            unigram = sum(self.frequency[word] * value for word, value in values.items())
            escaped[start] = self.escape * escape_emission + (1 - self.escape) * unigram
            base[start] = self.escape * escape_emission + (1 - self.escape) * self.backoff * unigram
            word_values[start] = values
        probability = 0.0
        for length in range(1, size + 1):
            for word in self.suffixes.get(text[:length], ()):
                probability += (1 - self.escape) * self.frequency[word] * future(length, word) / self.mean
            probability += (self.escape * self.continuation ** (length - 1)
                            * alphabet_size ** -float(length) * escaped[length] / self.mean)
        for length, words in self.by_length.items():
            if length > size:
                for word in words:
                    matches = sum(word[offset:offset + size] == text for offset in range(length - size))
                    probability += matches * (1 - self.escape) * self.frequency[word] / self.mean
        probability += (self.escape * self.continuation ** size * alphabet_size ** -float(size)
                        / (self.stop * self.mean))
        return probability

    def score(self, text):
        value = self.probability(text)
        return math.log(value) if value else -math.inf


@lru_cache(maxsize=1)
def trained_model():
    record = json.loads(BIGRAMS.read_text())
    if record['archive_sha256'] != ARCHIVE_SHA256 or tuple(record['training_works']) != TRAIN:
        raise ValueError('Unexpected bigram corpus provenance')
    if record['word_fixture_sha256'] != hashlib.sha256(WORDS.read_bytes()).hexdigest():
        raise ValueError('Unexpected word count fixture')
    if record['escape_weight'] != 0.01 or record['backoff_weight'] != 0.1:
        raise ValueError('Unexpected bigram mixture weights')
    counts = json.loads(WORDS.read_text())['counts']
    words = sorted(counts)
    bigrams = {(words[a], words[b]): count for a, b, count in record['pairs']}
    return BigramLexicalModel(counts, bigrams)


def rebuild(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError('Unexpected archive SHA-256')
    counts = Counter()
    pairs = Counter()
    with ZipFile(path) as archive:
        for work in TRAIN:
            _, _, body = archive.read(f'gutenberg/{work}.txt').partition(b'\n')
            tokens = [token.decode('ascii') for token in re.findall(rb'[A-Z]+', body.upper())]
            counts.update(tokens)
            pairs.update(zip(tokens, tokens[1:] + tokens[:1]))
    if counts != json.loads(WORDS.read_text())['counts']:
        raise ValueError('Word counts differ from the existing pinned fixture')
    indices = {word: index for index, word in enumerate(sorted(counts))}
    record = {'archive_sha256': ARCHIVE_SHA256, 'training_works': list(TRAIN),
              'word_fixture_sha256': hashlib.sha256(WORDS.read_bytes()).hexdigest(),
              'word_index': 'lexicographically sorted word fixture keys',
              'boundary': 'each book closes with a last-to-first token transition',
              'escape_weight': 0.01, 'backoff_weight': 0.1,
              'pairs': sorted((indices[a], indices[b], count) for (a, b), count in pairs.items())}
    BIGRAMS.write_text(json.dumps(record, separators=(',', ':')) + '\n')
    trained_model.cache_clear()
    return len(pairs), sum(pairs.values())


def diagnostics():
    model = trained_model()
    rows = []

    def compare(source, trial, arm, truth, reading):
        actual, candidate = model.score(truth), model.score(reading)
        rows.append({'source': source, 'trial': trial, 'arm': arm, 'exact': truth == reading,
                     'truth': actual, 'candidate': candidate, 'candidate_minus_truth': candidate - actual})

    old_source = 'fourgram-recovery-readings.json'
    old = json.loads((DATA / old_source).read_text())
    for trial in old['trials']:
        for arm in trial['arms']:
            compare(old_source, trial['trial'], arm['name'], trial['truth'], arm['reading'])
    new_source = 'lexical-validation.json'
    new = json.loads((DATA / new_source).read_text())
    for trial in new['trials']:
        for arm in ('native', 'refined'):
            compare(new_source, trial['trial'], arm, trial['truth'], trial[arm]['reading'])
    refinement_source = 'lexical-refinement.json'
    refinement = json.loads((DATA / refinement_source).read_text())
    trial = next(row for row in refinement['disclosed_rank_diagnostics'] if row['trial'] == 10)
    truth = next(row['truth'] for row in old['trials'] if row['trial'] == 10)
    compare(refinement_source, 10, 'refined', truth, trial['endpoints'][0]['reading'])
    return {'escape_weight': 0.01, 'backoff_weight': 0.1,
            'bigram_fixture_sha256': hashlib.sha256(BIGRAMS.read_bytes()).hexdigest(),
            'source_sha256': {name: hashlib.sha256((DATA / name).read_bytes()).hexdigest()
                              for name in (old_source, new_source, refinement_source)},
            'comparisons': rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path)
    parser.add_argument('--save', type=Path)
    args = parser.parse_args()
    if args.archive:
        print('Distinct bigrams and transitions:', *rebuild(args.archive))
    print('Mean token length:', trained_model().mean)
    result = diagnostics()
    print(json.dumps(result, indent=2))
    if args.save:
        args.save.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
