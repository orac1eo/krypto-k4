from copy import deepcopy
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from fourgram_model import score
from native_k4_search import atomic_write, checkpoint_guard, selected_jobs, verify_checkpoint_results, main
from periods import DEFAULT_INPUT, read_cribs
from two_carry_wheels import decode


class NativeCheckpointTests(unittest.TestCase):
    def test_exclusive_lock_and_configuration_preservation(self):
        with TemporaryDirectory() as directory:
            path = Path(directory)
            with checkpoint_guard(path, b'first'):
                with self.assertRaisesRegex(RuntimeError, 'Another search'):
                    with checkpoint_guard(path, b'first'):
                        self.fail('Second writer acquired the lock')
            with self.assertRaisesRegex(ValueError, 'configuration differs'):
                with checkpoint_guard(path, b'other'):
                    self.fail('Mixed configuration was accepted')
            self.assertEqual((path / 'configuration.json').read_bytes(), b'first')
            with checkpoint_guard(path, b'first'):
                pass
            (path / 'configuration.json').unlink()
            (path / 'batch-00000.json').write_text('{}')
            with self.assertRaisesRegex(ValueError, 'no configuration provenance'):
                with checkpoint_guard(path, b'first'):
                    self.fail('Unprovenanced cache was accepted')

    def test_failed_atomic_publish_keeps_previous_batch(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'batch.json'
            atomic_write(path, b'previous')
            with patch.object(Path, 'replace', side_effect=OSError('simulated interruption')):
                with self.assertRaises(OSError):
                    atomic_write(path, b'new')
            self.assertEqual(path.read_bytes(), b'previous')
            self.assertEqual(list(Path(directory).glob('.checkpoint-*.tmp')), [])

    def test_restore_rejects_corrupted_procedures_and_rank_placements(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        job, _ = next(selected_jobs(ciphertext, cribs, [(12, 13, 2, 7, 11)]))
        reading = decode(ciphertext, job['setting'], job['alphabets'])
        row = {'seed': job['seed'], 'setting': list(job['setting']), 'alphabets': list(job['alphabets']),
               'reading': reading, 'score': score(reading, {i-1 for i, _ in cribs})}
        verify_checkpoint_results([job], [row])
        corruptions = []
        altered = deepcopy(row)
        altered['setting'][0] += 1
        corruptions.append(altered)
        altered = deepcopy(row)
        altered['score'] += 1
        corruptions.append(altered)
        altered = deepcopy(row)
        altered['alphabets'][0] = 'A' * 26
        corruptions.append(altered)
        # A common rotation preserves the cipher but violates this job's fixed placement.
        altered = deepcopy(row)
        altered['alphabets'] = [a[-1:] + a[:-1] for a in altered['alphabets']]
        corruptions.append(altered)
        for altered in corruptions:
            with self.assertRaises(ValueError):
                verify_checkpoint_results([job], [altered])

    def test_main_replays_a_verified_batch_without_running_search(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        setting = (12, 13, 2, 7, 11)
        job, label = next(selected_jobs(ciphertext, cribs, [setting]))
        reading = decode(ciphertext, setting, job['alphabets'])
        row = {'seed': job['seed'], 'setting': list(setting), 'alphabets': list(job['alphabets']),
               'reading': reading, 'score': score(reading, {i-1 for i, _ in cribs})}
        with TemporaryDirectory() as directory, \
                patch('sys.argv', ['native_k4_search.py', '--checkpoint', directory]), \
                patch('native_k4_search.scan', return_value=({}, [setting])), \
                patch('native_k4_search.selected_jobs', side_effect=lambda *args: iter([(job, label)])), \
                patch('native_k4_search.run_jobs', return_value=[row]) as search:
            reports = []
            for _ in range(2):
                output = StringIO()
                with redirect_stdout(output), redirect_stderr(StringIO()):
                    main()
                reports.append(json.loads(output.getvalue()))
            self.assertEqual(search.call_count, 1)
            self.assertEqual(reports[0]['results_sha256'], reports[1]['results_sha256'])
            self.assertEqual(reports[0]['top_fourgram'], reports[1]['top_fourgram'])
            self.assertEqual(reports[0]['top_lexical'], reports[1]['top_lexical'])
