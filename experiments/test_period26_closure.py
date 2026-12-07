"""Portable full-search evidence must reject missing work and altered bytes."""

import fcntl
import json
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from english_model import DATA
from period26_closure import (FILES, FULL_LABELS, TOTAL, digest, envelope, extract,
                              byte_hash, verify_bundle, verify_evidence)


def encoded(payload):
    return (json.dumps(dict(payload=payload, sha256=digest(payload))) + '\n').encode()


class ClosureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = DATA / 'period26-closure'
        cls.contents = {name: (cls.directory / name).read_bytes() for name in FILES}

    def test_complete_bundle_without_native_processes(self):
        with patch('subprocess.run', side_effect=AssertionError('Unexpected native execution')), \
             patch('subprocess.Popen', side_effect=AssertionError('Unexpected native execution')):
            result = verify_bundle(self.directory)
        self.assertTrue(result['complete'])
        self.assertEqual(result['canonical_pairs'], TOTAL)
        self.assertEqual(result['full_labelled_pairs'], FULL_LABELS)
        self.assertEqual(result['implicit_complete_key_labels'], FULL_LABELS * 26**3)
        self.assertEqual(result['old_chunks'], 225)
        self.assertEqual(result['old_prefix_counters']['visited'], 22500000)
        self.assertEqual(result['new_tail_counters']['visited'], TOTAL - 22500000)

    def test_byte_corruption_is_rejected(self):
        with TemporaryDirectory(prefix='k4-closure-corruption-') as directory:
            target = Path(directory) / 'bundle'
            copytree(self.directory, target)
            path = target / 'tails/range-0.json'
            path.write_bytes(path.read_bytes() + b'\n')
            with self.assertRaisesRegex(ValueError, 'Archived file changed'):
                verify_bundle(target)

    def test_independent_audit_matches_preserved_files_and_result(self):
        audit = json.loads((DATA / 'period26-closure-audit.json').read_text())
        index = json.loads((self.directory / 'manifest.json').read_text())
        result = index['result']
        for name, source in FILES.items():
            self.assertEqual(index['files'][name]['sha256'], audit['preserved_file_sha256'][source])
        for key in ('complete', 'canonical_pairs', 'full_labelled_pairs',
                    'implicit_complete_key_labels', 'old_chunks', 'new_chunks',
                    'source_manifest_sha256'):
            self.assertEqual(result[key], audit[key])
        self.assertEqual(result['old_prefix_counters'], audit['old_counters'])
        self.assertEqual(result['new_tail_counters'], audit['new_counters'])
        for key, value in result['winner'].items():
            self.assertEqual(value, audit['winner'][key])
        exact_source = Path(__file__).with_name('period24_complete.cpp')
        self.assertEqual(byte_hash(exact_source.read_bytes()), audit['independent_exact_source_sha256'])

    def test_incomplete_chain_cannot_be_hidden_by_valid_envelope(self):
        contents = dict(self.contents)
        state = envelope(contents['tails/range-0.json'])
        state['next'] -= 1
        contents['tails/range-0.json'] = encoded(state)
        with self.assertRaisesRegex(ValueError, 'cursor or incumbent'):
            verify_evidence(contents)

    def test_preserved_prefix_and_terminal_status_are_checked(self):
        contents = dict(self.contents)
        state = envelope(contents['prefixes/range-0.json'])
        state['next'] -= 1
        contents['prefixes/range-0.json'] = encoded(state)
        with self.assertRaisesRegex(ValueError, 'predecessor bytes changed'):
            verify_evidence(contents)
        contents = dict(self.contents)
        status = envelope(contents['run-status.json'])
        status['complete_full_census'] = False
        contents['run-status.json'] = encoded(status)
        with self.assertRaisesRegex(ValueError, 'terminal full coverage'):
            verify_evidence(contents)

    def test_missing_terminal_status_creates_no_archive(self):
        with TemporaryDirectory(prefix='k4-closure-incomplete-') as directory:
            output = Path(directory) / 'output'
            with self.assertRaisesRegex(ValueError, 'no terminal status'):
                extract(directory, output)
            self.assertFalse(output.exists())

    def test_busy_late_tail_lock_creates_no_archive_and_releases_locks(self):
        with TemporaryDirectory(prefix='k4-closure-locks-') as directory:
            source, output = Path(directory) / 'run', Path(directory) / 'output'
            for name, relative in FILES.items():
                path = source / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(self.contents[name])
            for i in range(6):
                (source / 'ranges' / f'range-{i}.json.lock').touch()
            with (source / 'ranges/range-4.json.lock').open('rb') as blocker:
                fcntl.flock(blocker, fcntl.LOCK_EX | fcntl.LOCK_NB)
                with self.assertRaisesRegex(RuntimeError, 'tail writer is still active'):
                    extract(source, output)
                self.assertFalse(output.exists())
                with (source / 'ranges/range-0.json.lock').open('rb') as earlier:
                    fcntl.flock(earlier, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    fcntl.flock(earlier, fcntl.LOCK_UN)


if __name__ == '__main__':
    unittest.main()
