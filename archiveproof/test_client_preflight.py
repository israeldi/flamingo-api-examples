"""Offline destination regressions using the original public comparison fixtures."""
from contextlib import redirect_stderr, redirect_stdout
import copy
import importlib.util
import io
import json
import os
from pathlib import Path
import stat
import tempfile
import unittest
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('archiveproof_client_under_test', HERE / 'client.py')
CLIENT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CLIENT)


class OutputPreflightTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.output = self.root / 'comparison'
        self.receipt = json.loads((HERE / 'demo' / 'receipt.json').read_text())
        self.post = self.start_patch(patch.object(CLIENT, 'post', return_value=copy.deepcopy(self.receipt)))
        self.start_patch(patch.dict(os.environ, {'RAPIDAPI_KEY': 'FICTIONAL_KEY_FOR_OFFLINE_TEST'}, clear=True))
        for transport in ('HTTPSConnection', 'HTTPConnection'):
            self.start_patch(patch.object(CLIENT.http.client, transport,
                                         side_effect=AssertionError('Network access is forbidden in this test.')))

    def start_patch(self, patcher):
        value = patcher.start()
        self.addCleanup(patcher.stop)
        return value

    def run_client(self, output=None, operation='compare'):
        sources = ([str(HERE / 'archive-before.pdf')] if operation == 'validate' else
                   [str(HERE / 'archive-before.pdf'), str(HERE / 'archive-after.pdf')])
        self.stdout, self.stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(self.stdout), redirect_stderr(self.stderr):
            return CLIENT.main([operation, *sources, '--profile', '2b',
                                '--output-dir', str(output or self.output)])

    def assert_local_rejection(self, output=None, operation='compare'):
        self.assertEqual(self.run_client(output, operation), 1)
        self.post.assert_not_called()
        self.assertEqual(self.stdout.getvalue(), '')
        self.assertFalse(json.loads(self.stderr.getvalue())['automatic_retry'])

    def require_posix_permissions(self):
        if os.name != 'posix' or os.geteuid() == 0:
            self.skipTest('Real permission checks require a non-root POSIX user.')

    def test_missing_parent_stops_compare_before_processing(self):
        self.assert_local_rejection(self.root / 'missing' / 'comparison')
        self.assertIn('No API request was sent', self.stderr.getvalue())
        self.assertEqual(list(self.root.iterdir()), [])

    def test_missing_parent_stops_validate_before_processing(self):
        self.assert_local_rejection(self.root / 'missing' / 'validation', 'validate')
        self.assertIn('No API request was sent', self.stderr.getvalue())
        self.assertEqual(list(self.root.iterdir()), [])

    def test_file_used_as_parent_is_preserved(self):
        parent = self.root / 'not-a-directory'
        parent.write_bytes(b'original parent file')
        self.assert_local_rejection(parent / 'comparison')
        self.assertEqual(parent.read_bytes(), b'original parent file')
        self.assertEqual(list(self.root.iterdir()), [parent])

    def test_read_only_parent_stops_before_processing(self):
        self.require_posix_permissions()
        parent = self.root / 'read-only'
        parent.mkdir()
        parent.chmod(0o500)
        try:
            self.assert_local_rejection(parent / 'comparison')
            self.assertIn('No API request was sent', self.stderr.getvalue())
            self.assertEqual(list(parent.iterdir()), [])
        finally:
            parent.chmod(0o700)

    def test_probe_creation_error_stops_before_processing(self):
        with patch.object(CLIENT.tempfile, 'TemporaryFile', side_effect=OSError('fictional disk error')):
            self.assert_local_rejection()
        self.assertIn('No API request was sent', self.stderr.getvalue())
        self.assertEqual(list(self.root.iterdir()), [])

    def test_existing_output_directory_is_preserved(self):
        self.output.mkdir()
        original = self.output / 'receipt.json'
        original.write_bytes(b'keep existing receipt')
        self.assert_local_rejection()
        self.assertEqual(original.read_bytes(), b'keep existing receipt')
        self.assertEqual(list(self.output.iterdir()), [original])

    def test_existing_output_file_is_preserved(self):
        self.output.write_bytes(b'keep existing file')
        self.assert_local_rejection()
        self.assertEqual(self.output.read_bytes(), b'keep existing file')

    def test_dangling_output_symlink_is_preserved(self):
        target = self.root / 'absent-target'
        try:
            self.output.symlink_to(target, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest('Symlinks are unavailable in this environment.')
        self.assert_local_rejection()
        self.assertTrue(self.output.is_symlink())
        self.assertFalse(target.exists())

    def test_success_saves_verified_original_artifacts_without_probes(self):
        self.assertEqual(self.run_client(), 0)
        self.post.assert_called_once()
        self.assertEqual(self.stderr.getvalue(), '')
        self.assertEqual(json.loads((self.output / 'receipt.json').read_text()), self.receipt)
        for name in ('before-verapdf.xml', 'after-verapdf.xml'):
            self.assertEqual((self.output / name).read_bytes(), (HERE / 'demo' / name).read_bytes())
        self.assertEqual(list(self.root.iterdir()), [self.output])
        self.assertEqual(sorted(path.name for path in self.output.iterdir()),
                         ['after-verapdf.xml', 'before-verapdf.xml', 'receipt.json'])
        if os.name == 'posix':
            self.assertEqual(stat.S_IMODE(self.output.stat().st_mode), 0o700)
            for path in self.output.iterdir():
                self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)

    def test_probe_does_not_create_output_directory_before_processing(self):
        parent = self.root / 'existing-parent'
        parent.mkdir()
        output = parent / 'comparison'

        def inspected_post(*args):
            self.assertEqual(list(parent.iterdir()), [])
            self.assertFalse(output.exists())
            return copy.deepcopy(self.receipt)

        self.post.side_effect = inspected_post
        self.assertEqual(self.run_client(output), 0)
        self.post.assert_called_once()
        self.assertEqual(list(parent.iterdir()), [output])

    def test_transport_failure_leaves_no_output_or_probe(self):
        self.post.side_effect = CLIENT.ClientError('Fictional processing failure; do not retry automatically.')
        self.assertEqual(self.run_client(), 1)
        self.post.assert_called_once()
        self.assertEqual(self.stdout.getvalue(), '')
        self.assertEqual(list(self.root.iterdir()), [])

    def test_source_and_report_hash_mismatches_still_prevent_saving(self):
        for field in ('input_sha256', 'raw_report'):
            with self.subTest(field=field):
                receipt = copy.deepcopy(self.receipt)
                if field == 'input_sha256':
                    receipt['documents']['before'][field] = '0' * 64
                else:
                    receipt['documents']['before'][field]['sha256'] = '0' * 64
                self.post.return_value = receipt
                self.assertEqual(self.run_client(), 1)
                self.assertEqual(self.stdout.getvalue(), '')
                self.assertEqual(list(self.root.iterdir()), [])

    def test_output_created_after_preflight_is_not_overwritten(self):
        original = self.output / 'receipt.json'

        def concurrent_output(*args):
            self.output.mkdir()
            original.write_bytes(b'created by another process')
            return copy.deepcopy(self.receipt)

        self.post.side_effect = concurrent_output
        self.assertEqual(self.run_client(), 1)
        self.post.assert_called_once()
        self.assertEqual(self.stdout.getvalue(), '')
        self.assertNotIn('No API request was sent', self.stderr.getvalue())
        self.assertEqual(original.read_bytes(), b'created by another process')
        self.assertEqual(list(self.output.iterdir()), [original])

    def test_permission_change_after_processing_reports_failure(self):
        self.require_posix_permissions()
        parent = self.root / 'existing-parent'
        parent.mkdir()

        def revoke_permission(*args):
            parent.chmod(0o500)
            return copy.deepcopy(self.receipt)

        self.post.side_effect = revoke_permission
        try:
            self.assertEqual(self.run_client(parent / 'comparison'), 1)
            self.post.assert_called_once()
            self.assertEqual(self.stdout.getvalue(), '')
            self.assertNotIn('No API request was sent', self.stderr.getvalue())
            self.assertEqual(list(parent.iterdir()), [])
        finally:
            parent.chmod(0o700)

    def test_parent_removed_after_processing_reports_failure(self):
        parent = self.root / 'existing-parent'
        parent.mkdir()

        def remove_parent(*args):
            parent.rmdir()
            return copy.deepcopy(self.receipt)

        self.post.side_effect = remove_parent
        self.assertEqual(self.run_client(parent / 'comparison'), 1)
        self.post.assert_called_once()
        self.assertEqual(self.stdout.getvalue(), '')
        self.assertNotIn('No API request was sent', self.stderr.getvalue())
        self.assertEqual(list(self.root.iterdir()), [])

    def test_partial_save_failure_cleans_only_new_output(self):
        preserved = self.root / 'unrelated.txt'
        preserved.write_bytes(b'keep unrelated work')
        with patch.object(CLIENT.os, 'fsync', side_effect=OSError('fictional save failure')):
            self.assertEqual(self.run_client(), 1)
        self.post.assert_called_once()
        self.assertEqual(self.stdout.getvalue(), '')
        self.assertEqual(preserved.read_bytes(), b'keep unrelated work')
        self.assertEqual(list(self.root.iterdir()), [preserved])


if __name__ == '__main__':
    unittest.main()
