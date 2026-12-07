"""Immutable-prefix handoff, interrupted tails and exact coverage checks."""

import copy
import fcntl
from pathlib import Path
from shutil import copytree, which
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter
import unittest
from unittest.mock import patch

import period26_canonical as old
from period26_orbits import dense_ordinal
from period26_ranges import WINNER, atomic_json, load_checkpoint
from period26_tail import (COUNTERS, context, execute, file_hash, pilot, progress, read_evidence,
                           rebuilt_old_context, run_range, snapshot, summarize, validate_state)


@unittest.skipUnless(which('g++'), 'g++ unavailable')
class TailHandoffTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = TemporaryDirectory(prefix='k4-tail-tests-')
        cls.base = Path(cls.temporary.name)
        cls.directory = cls.base / 'pilot'
        cls.result = pilot(cls.directory)
        cls.tail = cls.directory / 'tail'
        cls.ctx = context(cls.tail)
        cls.plan = load_checkpoint(cls.tail / 'run-plan.json')

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def test_prefixes_are_unchanged_and_absent_from_new_chunk_chains(self):
        self.assertTrue(self.result['source_files_unchanged'])
        self.assertTrue(self.result['result']['scope_complete'])
        self.assertFalse(self.result['result']['complete_full_census'])
        self.assertNotIn('represented_full_labels', self.result['result'])
        self.assertEqual(self.result['result']['old_prefix_counters']['visited'], 192)
        self.assertEqual(self.result['result']['new_tail_counters']['visited'], 576)
        for index, prefix in enumerate(self.ctx['prefixes']):
            source = self.directory / 'source' / 'ranges' / f'range-{index}.json'
            preserved = self.tail / 'evidence' / 'prefixes' / f'range-{index}.json'
            self.assertEqual(source.read_bytes(), preserved.read_bytes())
            state = load_checkpoint(self.tail / 'ranges' / f'range-{index}.json')
            self.assertEqual(state['start'], prefix['next'])
            self.assertTrue(all(row['start'] >= prefix['next'] for row in state['chunks']))
        self.assertEqual(progress(self.ctx, self.tail),
                         summarize(self.ctx, [load_checkpoint(self.tail / 'ranges' / f'range-{i}.json') for i in range(6)]))

    def test_interrupted_tail_resume_and_external_seed(self):
        start, end = self.plan['tails'][0]
        seed_dense = dense_ordinal(self.ctx['manifest']['seed']['ordinal'], self.ctx['orbit'])
        self.assertTrue(all(not a <= seed_dense < b for a, b in self.plan['tails']))
        path = self.base / 'resume.json'
        first = run_range(self.ctx, start, end, path, chunk_size=8, max_chunks=1)
        self.assertEqual(first['next'], start + 8)
        with patch('period26_tail.subprocess.run', side_effect=subprocess.TimeoutExpired('engine', 0.01)):
            interrupted = run_range(self.ctx, start, end, path, chunk_size=8, deadline=perf_counter() + 1)
        self.assertEqual(interrupted, first)
        self.assertEqual(load_checkpoint(path), first)
        finished = run_range(self.ctx, start, end, path, chunk_size=32)
        self.assertEqual(finished['next'], end)
        self.assertEqual(sum(row['visited'] for row in finished['chunks']), end - start)
        validate_state(finished, self.ctx, start, end)

    def test_reject_corrupt_chain_manifest_plan_and_prefix_evidence(self):
        start, end = self.plan['tails'][0]
        original = load_checkpoint(self.tail / 'ranges' / 'range-0.json')
        for field in ('next', 'start'):
            damaged = copy.deepcopy(original)
            damaged[field] += 1
            with self.assertRaises(ValueError):
                validate_state(damaged, self.ctx, start, end)
        damaged = copy.deepcopy(original)
        damaged['chunks'][0]['start'] += 1
        with self.assertRaises(ValueError):
            validate_state(damaged, self.ctx, start, end)
        damaged = copy.deepcopy(original)
        damaged['manifest']['source_hashes']['period26_tail.cpp'] = '0' * 64
        with self.assertRaises(ValueError):
            validate_state(damaged, self.ctx, start, end)
        plan = copy.deepcopy(self.plan)
        plan['tails'][0][0] += 1
        with self.assertRaises(ValueError):
            execute(self.ctx, plan, self.base / 'bad-plan', seconds=1)
        evidence = self.base / 'damaged-evidence'
        copytree(self.tail / 'evidence', evidence)
        path = evidence / 'prefixes' / 'range-0.json'
        payload = load_checkpoint(path)
        payload['next'] += 1
        atomic_json(path, payload)  # A valid envelope checksum cannot hide altered evidence.
        with self.assertRaises(ValueError):
            read_evidence(evidence, self.base / 'bad-validation')
        manifest = copy.deepcopy(self.ctx['manifest']['old_manifest'])
        manifest['source_hashes']['period26_canonical.cpp'] = '0' * 64
        with self.assertRaises(ValueError):
            rebuilt_old_context(self.base / 'bad-old-source', manifest)

    def test_busy_late_source_lock_releases_earlier_locks(self):
        source = self.directory / 'source'
        destination = self.base / 'blocked-snapshot'
        with (source / 'ranges' / 'range-4.json.lock').open('a') as blocker:
            fcntl.flock(blocker, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.assertRaises(RuntimeError):
                snapshot(source, destination, 'pilot')
            self.assertFalse(destination.exists())
            with (source / 'ranges' / 'range-0.json.lock').open('a') as earlier:
                fcntl.flock(earlier, fcntl.LOCK_EX | fcntl.LOCK_NB)
                fcntl.flock(earlier, fcntl.LOCK_UN)

    def test_empty_tail_and_synthetic_full_union(self):
        # Synthetic counters test coverage bookkeeping only; no full scan is claimed.
        end = self.plan['tails'][0][1]
        empty = run_range(self.ctx, end, end, self.base / 'empty.json')
        self.assertEqual(empty['chunks'], [])
        self.assertEqual(empty['next'], end)
        ctx = dict(self.ctx)
        total = ctx['manifest']['total_pairs']
        ranges = [(i * total // 6, (i + 1) * total // 6) for i in range(6)]
        prefixes, tails = [], []
        for start, finish in ranges:
            chunk = dict(start=start, end=finish, visited=finish - start,
                         old_pruned=finish - start, shared_pruned=0, completed=0,
                         shared_lookups=0, exact_lookups=0, **ctx['manifest']['seed'])
            prefixes.append(dict(start=start, end=finish, next=finish, chunks=[chunk]))
            tails.append(dict(manifest=ctx['manifest'], start=finish, end=finish, next=finish,
                              best=ctx['manifest']['seed'], chunks=[]))
        ctx['prefixes'] = prefixes
        ctx['evidence'] = dict(self.ctx['evidence'], kind='production', ranges=ranges, scope_size=total)
        result = summarize(ctx, tails)
        self.assertTrue(result['complete_full_census'])
        self.assertEqual(result['covered_canonical_pairs'], total)
        self.assertEqual(result['new_tail_counters']['visited'], 0)
        self.assertEqual(result['represented_full_labels'], 265330418)
        damaged = copy.deepcopy(tails)
        damaged[2]['start'] -= 1
        with self.assertRaises(ValueError):
            summarize(ctx, damaged)
        damaged_ctx = dict(ctx, prefixes=copy.deepcopy(prefixes))
        damaged_ctx['prefixes'][1]['start'] += 1
        with self.assertRaises(ValueError):
            summarize(damaged_ctx, tails)


if __name__ == '__main__':
    unittest.main()
