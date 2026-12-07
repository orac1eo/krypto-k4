"""Durable chunk, cursor, deadline and exact-coverage regressions."""

import copy
import fcntl
from pathlib import Path
from shutil import which
from tempfile import TemporaryDirectory
from time import perf_counter
import unittest
from unittest.mock import patch

import progressive24_run as run


@unittest.skipUnless(which('g++'), 'g++ unavailable')
class DurableCompletionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ctx = run.context()
        cls.directory = TemporaryDirectory(prefix='k4-progressive24-tests-')

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def place(self, name):
        return Path(self.directory.name)/name

    def test_partial_resume_and_immutable_chunks(self):
        directory = self.place('resume')
        first = run.run_range(self.ctx, 0, 4, directory, perf_counter()+30, chunk_size=2, max_chunks=1)
        self.assertEqual(first['next'], 2)
        chunk = directory/run.chunk_name(0, 2)
        original_bytes = chunk.read_bytes()
        final = run.run_range(self.ctx, 0, 4, directory, perf_counter()+30, chunk_size=2)
        self.assertEqual(final['next'], 4)
        self.assertEqual(chunk.read_bytes(), original_bytes)
        self.assertEqual(final, run.run_range(self.ctx, 0, 4, directory, perf_counter()+30, chunk_size=2))
        self.assertEqual(len(run.merge(self.ctx, [final], [(0, 4)], [directory])), 4)
        with self.assertRaises(ValueError):
            run.merge(self.ctx, [first], [(0, 4)], [directory])

    def test_orphan_chunk_is_verified_and_adopted(self):
        directory = self.place('orphan')
        chunk = run.compute_chunk(self.ctx, 4, 6, perf_counter()+30)
        run.atomic_json(directory/run.chunk_name(4, 6), chunk)
        with patch('progressive24_run.compute_chunk', wraps=run.compute_chunk) as compute:
            state = run.run_range(self.ctx, 4, 8, directory, perf_counter()+30, chunk_size=2)
        self.assertEqual(state['next'], 8)
        self.assertEqual(compute.call_count, 1)
        self.assertEqual(compute.call_args.args[1:3], (6, 8))

    def test_empty_tail_never_launches_native_work(self):
        with patch('progressive24_run.compute_chunk') as compute:
            state = run.run_range(self.ctx, 15224, 15224, self.place('empty'), perf_counter()+30)
        compute.assert_not_called()
        self.assertEqual(state['next'], 15224)
        self.assertEqual(state['chunks'], [])

    def test_lock_manifest_and_chunk_corruption_rejected(self):
        directory = self.place('locked')
        directory.mkdir()
        with (directory/'writer.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.assertRaises(RuntimeError):
                run.run_range(self.ctx, 8, 10, directory, perf_counter()+30)
        state = run.run_range(self.ctx, 8, 10, directory, perf_counter()+30)
        wrong = dict(self.ctx, manifest_hash='0'*64)
        with self.assertRaises(ValueError):
            run.run_range(wrong, 8, 10, directory, perf_counter()+30)
        path = directory/run.chunk_name(8, 10)
        chunk = run.load_checkpoint(path)
        chunk['records'][0]['score'] += 1
        run.atomic_json(path, chunk)
        with self.assertRaises(ValueError):
            run.validate_cursor(self.ctx, state, directory, 8, 10)

    def test_actual_timeout_preserves_cursor_and_resumes(self):
        child = self.place('slow-child')
        child.write_text('#!/bin/sh\nexec sleep 5\n')
        child.chmod(0o700)
        directory = self.place('timeout')
        slow = dict(self.ctx, binary=child)
        state = run.run_range(slow, 10, 12, directory, perf_counter()+0.2)
        self.assertEqual(state['next'], 10)
        self.assertEqual(list(directory.glob('chunk-*.json')), [])
        resumed = run.run_range(self.ctx, 10, 12, directory, perf_counter()+30)
        self.assertEqual(resumed['next'], 12)

    def test_plan_exact_coverage_and_mismatch(self):
        plan = run.production_plan(self.ctx)
        self.assertEqual(plan['ranges'][0][0], 0)
        self.assertEqual(plan['ranges'][-1][1], 15224)
        self.assertEqual(sum(end-start for start, end in plan['ranges']), 15224)
        self.assertTrue(all(left[1]==right[0] for left, right in zip(plan['ranges'], plan['ranges'][1:])))
        directory = self.place('plan')
        run.prepare_plan(self.ctx, directory)
        changed = copy.deepcopy(self.ctx)
        changed['manifest']['parents'] += 1
        with self.assertRaises(ValueError):
            run.prepare_plan(changed, directory)
        bad = copy.deepcopy(plan)
        bad['ranges'][0][1] -= 1
        with self.assertRaises(ValueError):
            run.execute(self.ctx, bad, directory, 1)


if __name__ == '__main__':
    unittest.main()
