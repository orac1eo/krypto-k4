"""Coverage, reversal, original-ordinal ties and deadline tests."""

import copy
from pathlib import Path
from random import Random
from shutil import which
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter
import unittest
from unittest.mock import patch

from period26_canonical import (COUNTERS, canonical_seed, context, execute_plan, load_checkpoint,
                                merge, original_reference, production_plan, run_range, validate_ranges)
from period26_orbits import dense_ordinal, mate_ordinal, original_ordinal
from period26_shared_bound import locate
from periodic_keyword_alphabets import recover
from fourgram_model import score


@unittest.skipUnless(which('g++'), 'g++ unavailable')
class CanonicalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = TemporaryDirectory(prefix='k4-canonical-tests-')
        cls.ctx = context(cls.directory.name)

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def test_factorized_orbit_count_and_inverse_mapping(self):
        orbit = self.ctx['orbit']
        self.assertEqual(orbit['certificate']['canonical_pairs'], 132665209)
        self.assertEqual(orbit['certificate']['group_partners'], list(range(24, -1, -1)))
        self.assertEqual(len(orbit['canonical'][12]['plain']), 1199)
        rng = Random(61013)
        positions = [0, 132665208, *orbit['dense_ends'][:-1]]
        positions += [rng.randrange(132665209) for _ in range(1000)]
        for dense in positions:
            original = original_ordinal(dense, orbit)
            mate = mate_ordinal(original, self.ctx['alphabets'], self.ctx['groups'], orbit)
            self.assertEqual(dense_ordinal(original, orbit), dense)
            self.assertIsNone(dense_ordinal(mate, orbit))
            self.assertLess(original, mate)
            self.assertEqual(mate_ordinal(mate, self.ctx['alphabets'], self.ctx['groups'], orbit), original)

    def test_noncanonical_seed_preserves_reading_and_negates_key(self):
        ctx, orbit = self.ctx, self.ctx['orbit']
        original = orbit['full_ends'][-1]-1
        _, left, right = locate(original, ctx['groups'], ctx['ends'])
        plain, cipher = ctx['alphabets'][left], ctx['alphabets'][right]
        recovered = recover(ctx['ciphertext'], ctx['cribs'], plain, cipher, 26, [3, 7, 19])
        seed = dict(ordinal=original, plaintext_id=left, ciphertext_id=right,
                    assignment_index=3*676+7*26+19,
                    score=score(recovered['reading'], {i-1 for i, _ in ctx['cribs']}))
        converted = canonical_seed(seed, ctx, orbit)
        self.assertLess(converted['ordinal'], original)
        self.assertEqual(converted['assignment_index'], 23*676+19*26+7)

    def test_resume_across_original_ordinal_gap_matches_original_engine(self):
        orbit = self.ctx['orbit']
        start = orbit['dense_ends'][12]+908
        end = start+8
        path = Path(self.directory.name)/'resume-gap.json'
        first = run_range(self.ctx, start, end, path, chunk_size=4, max_chunks=1)
        self.assertEqual(first['next'], start+4)
        resumed = run_range(self.ctx, start, end, path, chunk_size=4)
        actual = merge([resumed], [(start, end)], 132665209)
        reference = original_reference(self.ctx, [(start, end)])
        for key in (*COUNTERS, 'best'):
            self.assertEqual(actual[key], reference[key])

    def test_subprocess_timeout_keeps_last_durable_cursor(self):
        path = Path(self.directory.name)/'timeout.json'
        with patch('period26_canonical.subprocess.run', side_effect=subprocess.TimeoutExpired('engine', 0.1)) as process:
            state = run_range(self.ctx, 500, 508, path, chunk_size=4, deadline=perf_counter()+10)
        self.assertEqual(state['next'], 500)
        self.assertEqual(load_checkpoint(path)['next'], 500)
        self.assertGreater(process.call_args.kwargs['timeout'], 0)
        resumed = run_range(self.ctx, 500, 508, path, chunk_size=4)
        self.assertEqual(resumed['next'], 508)

    def test_actual_child_timeout_discards_uncommitted_chunk(self):
        script = Path(self.directory.name)/'slow-child'
        script.write_text('#!/bin/sh\nexec sleep 5\n')
        script.chmod(0o700)
        slow = dict(self.ctx, binary=script)
        path = Path(self.directory.name)/'actual-timeout.json'
        began = perf_counter()
        state = run_range(slow, 600, 608, path, deadline=began+0.15)
        self.assertLess(perf_counter()-began, 2)
        self.assertEqual(state['next'], 600)
        self.assertEqual(load_checkpoint(path)['next'], 600)
        resumed = run_range(self.ctx, 600, 608, path)
        self.assertEqual(resumed['next'], 608)

    def test_full_plan_exact_coverage_and_deadline_status_without_native_launch(self):
        plan = production_plan(self.ctx)
        self.assertEqual(validate_ranges(plan['ranges'], 132665209), 132665209)
        self.assertEqual(plan['ranges'][0][0], 0)
        self.assertEqual(plan['ranges'][-1][1], 132665209)
        for left, right in zip(plan['ranges'], plan['ranges'][1:]):
            self.assertEqual(left[1], right[0])
        with TemporaryDirectory(prefix='k4-canonical-deadline-') as directory:
            with patch('period26_canonical.native_chunk', side_effect=subprocess.TimeoutExpired('mock', 0.1)):
                result = execute_plan(self.ctx, plan, directory, seconds=1)
            self.assertEqual(result['status'], 'budget_exhausted')
            self.assertEqual(result['covered_canonical_pairs'], 0)
            self.assertNotIn('represented_full_labels', result)
            self.assertEqual(len(list((Path(directory)/'ranges').glob('*.json'))), 6)
        bad = copy.deepcopy(plan)
        bad['ranges'][0] = (0, 3)
        with self.assertRaises(ValueError):
            execute_plan(self.ctx, bad, self.directory.name, seconds=1)


if __name__ == '__main__':
    unittest.main()
