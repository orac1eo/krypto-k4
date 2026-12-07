"""Checkpoint, coverage and independent-engine tests for the range pilot."""

import copy
import fcntl
import json
from pathlib import Path
from shutil import which
from tempfile import TemporaryDirectory
import unittest

from fourgram_model import score
from period24_keyword_completion import run_jobs
from period26_ranges import (COUNTERS, WINNER, atomic_json, context, load_checkpoint,
                             merge, native_chunk, pilot, run_range, validate_ranges, winner_order)
from period26_shared_bound import locate
from periodic_keyword_alphabets import recover


class CoverageTests(unittest.TestCase):
    def test_disjoint_exact_scope_and_global_ties(self):
        self.assertEqual(validate_ranges([(0, 3), (8, 12)], 20), 7)
        for ranges in ([(0, 3), (2, 4)], [(8, 12), (0, 3)], [(0, 21)]):
            with self.assertRaises(ValueError):
                validate_ranges(ranges, 20)
        candidates = [dict(score=7, ordinal=9, assignment_index=0),
                      dict(score=7, ordinal=2, assignment_index=8),
                      dict(score=7, ordinal=2, assignment_index=3)]
        self.assertEqual(min(candidates, key=winner_order), candidates[2])


@unittest.skipUnless(which('g++'), 'g++ unavailable')
class CheckpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = TemporaryDirectory(prefix='k4-range-tests-')
        cls.ctx = context(cls.directory.name)

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def test_independent_exact_engine_at_declared_ordinals(self):
        ordinals = [0, self.ctx['ends'][1], 26221, self.ctx['ends'][-1]-1]
        jobs, outputs = [], []
        for ordinal in ordinals:
            _, left, right = locate(ordinal, self.ctx['groups'], self.ctx['ends'])
            plain, cipher = self.ctx['alphabets'][left], self.ctx['alphabets'][right]
            recovered = recover(self.ctx['ciphertext'], self.ctx['cribs'], plain, cipher, 26)
            seed = dict(ordinal=ordinal, plaintext_id=left, ciphertext_id=right, assignment_index=0,
                        score=score(recovered['reading'], {i-1 for i, _ in self.ctx['cribs']}))
            outputs.append(native_chunk(self.ctx, ordinal, ordinal+1, seed))
            jobs.append(dict(ciphertext=self.ctx['ciphertext'], cribs=self.ctx['cribs'],
                             plain_alphabet=plain, cipher_alphabet=cipher, key_mask=recovered['key_mask']))
        independent, _ = run_jobs(jobs)
        for output, exact in zip(outputs, independent):
            self.assertEqual((output['score'], output['assignment_index']),
                             (exact['score'], exact['assignment_index']))
            self.assertEqual(output['completed'], 1)

    def test_interrupted_resume_and_complete_idempotence(self):
        path = Path(self.directory.name)/'resume.json'
        partial = run_range(self.ctx, 100, 116, path, chunk_size=8, max_chunks=1)
        self.assertEqual(partial['next'], 108)
        resumed = run_range(self.ctx, 100, 116, path, chunk_size=8)
        direct = run_range(self.ctx, 100, 116, Path(self.directory.name)/'direct.json', chunk_size=8)
        left = merge([resumed], [(100, 116)], self.ctx['ends'][-1])
        right = merge([direct], [(100, 116)], self.ctx['ends'][-1])
        for key in (*COUNTERS, 'best', 'chunks'):
            self.assertEqual(left[key], right[key])
        self.assertEqual(resumed, run_range(self.ctx, 100, 116, path, chunk_size=8))
        with self.assertRaises(ValueError):
            merge([resumed], [(100, 117)], self.ctx['ends'][-1])
        with self.assertRaises(ValueError):
            merge([partial], [(100, 116)], self.ctx['ends'][-1])

    def test_mismatched_manifest_and_corrupted_checkpoint(self):
        path = Path(self.directory.name)/'mismatch.json'
        state = run_range(self.ctx, 200, 208, path, chunk_size=4, max_chunks=1)
        changed = dict(self.ctx, manifest=dict(self.ctx['manifest'], version=999))
        with self.assertRaisesRegex(ValueError, 'input or range mismatch'):
            run_range(changed, 200, 208, path)
        bad = copy.deepcopy(state)
        bad['chunks'][0]['score'] += 1
        bad['best']['score'] += 1
        atomic_json(path, bad)
        with self.assertRaises(AssertionError):
            run_range(self.ctx, 200, 208, path)
        envelope = json.loads(path.read_text())
        envelope['payload']['next'] += 1
        path.write_text(json.dumps(envelope))
        with self.assertRaisesRegex(ValueError, 'checksum mismatch'):
            load_checkpoint(path)

    def test_benchmark_rejects_reused_checkpoint_directory(self):
        with TemporaryDirectory(prefix='k4-used-benchmark-') as directory:
            (Path(directory)/'serial').mkdir()
            with self.assertRaisesRegex(ValueError, 'fresh serial and parallel'):
                pilot(directory)

    def test_exclusive_writer_lock(self):
        path = Path(self.directory.name)/'locked.json'
        with path.with_suffix('.json.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.assertRaisesRegex(RuntimeError, 'exclusive writer'):
                run_range(self.ctx, 300, 304, path)


if __name__ == '__main__':
    unittest.main()
