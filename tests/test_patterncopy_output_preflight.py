"""Offline PatternCopy destination regressions; no network or real credentials."""
from contextlib import contextmanager, redirect_stderr, redirect_stdout
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

import patterncopy_stamp as client


class OutputPreflightTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / 'fictional.pdf'
        # Only the CLI filesystem flow is exercised; PDF processing is intercepted.
        self.original = b'%PDF-1.4\nfictional input\n%%EOF\n'
        self.expected = b'%PDF-1.4\nfictional stamped output\n%%EOF\n'
        self.digest = hashlib.sha256(self.expected).hexdigest()
        self.source.write_bytes(self.original)
        self.output = self.root / 'stamped.pdf'
        self.stamp = self.start_patch(patch.object(
            client, 'stamp', return_value=(self.expected, self.digest)))
        self.network = self.start_patch(patch.object(
            client.http.client, 'HTTPSConnection',
            side_effect=AssertionError('Network access is forbidden in this test.')))
        self.start_patch(patch.dict(
            os.environ, {'RAPIDAPI_KEY': 'FICTIONAL_OFFLINE_KEY_ONLY'}, clear=True))

    def start_patch(self, patcher):
        value = patcher.start()
        self.addCleanup(patcher.stop)
        return value

    def run_client(self, output=None):
        args = ['patterncopy_stamp.py', str(self.source), '--text', 'Fictional example',
                '--output', str(self.output if output is None else output)]
        self.stdout, self.stderr = io.StringIO(), io.StringIO()
        with patch.object(sys, 'argv', args), redirect_stdout(self.stdout), redirect_stderr(self.stderr):
            return client.main()

    def assert_local_rejection(self, output=None, folder_error=False):
        with self.assertRaises(SystemExit) as rejected:
            self.run_client(output)
        self.assertEqual(rejected.exception.code, 1)
        self.stamp.assert_not_called()
        self.network.assert_not_called()
        self.assertEqual(self.stdout.getvalue(), '')
        self.assertEqual(self.source.read_bytes(), self.original)
        if folder_error:
            self.assertIn('writable existing output folder', self.stderr.getvalue())
            self.assertIn('No API request was sent', self.stderr.getvalue())

    def require_real_permissions(self):
        if os.name != 'posix' or os.geteuid() == 0:
            self.skipTest('Real permission checks require a non-root POSIX user.')

    def make_symlink(self, link, target, directory=False):
        try:
            link.symlink_to(target, target_is_directory=directory)
        except (OSError, NotImplementedError):
            self.skipTest('Symlinks are unavailable.')

    def test_missing_parent_stops_before_processing(self):
        self.assert_local_rejection(self.root / 'missing' / 'stamped.pdf', folder_error=True)
        self.assertEqual(list(self.root.iterdir()), [self.source])

    def test_read_only_parent_stops_before_processing(self):
        self.require_real_permissions()
        parent = self.root / 'read-only'
        parent.mkdir()
        parent.chmod(0o500)
        try:
            self.assert_local_rejection(parent / 'stamped.pdf', folder_error=True)
            self.assertEqual(list(parent.iterdir()), [])
        finally:
            parent.chmod(0o700)

    def test_regular_file_as_parent_is_preserved(self):
        parent = self.root / 'not-a-directory'
        parent.write_bytes(b'preserve parent')
        self.assert_local_rejection(parent / 'stamped.pdf', folder_error=True)
        self.assertEqual(parent.read_bytes(), b'preserve parent')

    def test_cyclic_parent_stops_before_processing(self):
        parent = self.root / 'loop'
        self.make_symlink(parent, parent, directory=True)
        self.assert_local_rejection(parent / 'stamped.pdf', folder_error=True)
        self.assertTrue(parent.is_symlink())

    def test_dangling_parent_symlink_is_preserved(self):
        parent = self.root / 'parent-link'
        missing = self.root / 'absent-parent'
        self.make_symlink(parent, missing, directory=True)
        self.assert_local_rejection(parent / 'stamped.pdf', folder_error=True)
        self.assertTrue(parent.is_symlink())
        self.assertFalse(missing.exists())

    def test_existing_output_file_is_preserved(self):
        self.output.write_bytes(b'existing output')
        self.assert_local_rejection()
        self.assertEqual(self.output.read_bytes(), b'existing output')

    def test_existing_output_directory_is_preserved(self):
        self.output.mkdir()
        marker = self.output / 'keep'
        marker.write_bytes(b'existing directory entry')
        self.assert_local_rejection()
        self.assertEqual(marker.read_bytes(), b'existing directory entry')

    def test_live_output_symlink_and_target_are_preserved(self):
        self.make_symlink(self.output, self.source)
        self.assert_local_rejection()
        self.assertTrue(self.output.is_symlink())

    def test_dangling_output_symlink_is_preserved(self):
        target = self.root / 'absent-target'
        self.make_symlink(self.output, target)
        self.assert_local_rejection()
        self.assertTrue(self.output.is_symlink())
        self.assertFalse(target.exists())

    def test_source_cannot_be_used_as_output(self):
        self.assert_local_rejection(self.source)

    def test_probe_creation_error_stops_before_processing(self):
        with patch.object(client.tempfile, 'TemporaryFile', side_effect=OSError('fictional disk error')):
            self.assert_local_rejection(folder_error=True)
        self.assertEqual(list(self.root.iterdir()), [self.source])

    def test_probe_write_error_stops_before_processing_and_cleans_probe(self):
        temporary_file = tempfile.TemporaryFile

        @contextmanager
        def failed_probe(*args, **kwargs):
            with temporary_file(*args, **kwargs) as probe:
                proxy = Mock(wraps=probe)
                proxy.write.side_effect = OSError('fictional full disk')
                yield proxy

        with patch.object(client.tempfile, 'TemporaryFile', side_effect=failed_probe):
            self.assert_local_rejection(folder_error=True)
        self.assertEqual(list(self.root.iterdir()), [self.source])

    def test_success_creates_only_private_output_after_processing(self):
        def inspect_then_process(*args, **kwargs):
            self.assertEqual(list(self.root.iterdir()), [self.source])
            return self.expected, self.digest

        self.stamp.side_effect = inspect_then_process
        self.assertIsNone(self.run_client())
        self.stamp.assert_called_once()
        self.network.assert_not_called()
        self.assertEqual(self.source.read_bytes(), self.original)
        self.assertEqual(self.output.read_bytes(), self.expected)
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), ['fictional.pdf', 'stamped.pdf'])
        self.assertEqual(json.loads(self.stdout.getvalue().splitlines()[0]),
                         {'output_bytes': len(self.expected), 'output_sha256': self.digest})
        if os.name == 'posix':
            self.assertEqual(stat.S_IMODE(self.output.stat().st_mode), 0o600)

    def test_success_through_existing_symlinked_parent(self):
        parent = self.root / 'destination'
        parent.mkdir()
        alias = self.root / 'alias'
        self.make_symlink(alias, parent, directory=True)
        output = alias / 'stamped.pdf'
        self.assertIsNone(self.run_client(output))
        self.stamp.assert_called_once()
        self.assertEqual(output.read_bytes(), self.expected)
        self.assertEqual([p.name for p in parent.iterdir()], ['stamped.pdf'])

    def test_processing_failure_leaves_no_output_or_probe(self):
        self.stamp.side_effect = client.ClientError('Fictional processing failure')
        with self.assertRaises(SystemExit) as rejected:
            self.run_client()
        self.assertEqual(rejected.exception.code, 1)
        self.stamp.assert_called_once()
        self.network.assert_not_called()
        self.assertEqual(list(self.root.iterdir()), [self.source])

    def test_output_created_after_preflight_is_not_overwritten(self):
        def concurrent_output(*args, **kwargs):
            self.output.write_bytes(b'created during processing')
            return self.expected, self.digest

        self.stamp.side_effect = concurrent_output
        with self.assertRaises(SystemExit):
            self.run_client()
        self.stamp.assert_called_once()
        self.assertEqual(self.output.read_bytes(), b'created during processing')
        self.assertNotIn('No API request was sent', self.stderr.getvalue())

    def test_output_symlink_created_after_preflight_is_preserved(self):
        def concurrent_symlink(*args, **kwargs):
            self.make_symlink(self.output, self.source)
            return self.expected, self.digest

        self.stamp.side_effect = concurrent_symlink
        with self.assertRaises(SystemExit):
            self.run_client()
        self.stamp.assert_called_once()
        self.assertTrue(self.output.is_symlink())
        self.assertEqual(self.source.read_bytes(), self.original)

    def test_parent_removed_after_preflight_fails_without_retry(self):
        parent = self.root / 'destination'
        parent.mkdir()

        def remove_parent(*args, **kwargs):
            parent.rmdir()
            return self.expected, self.digest

        self.stamp.side_effect = remove_parent
        with self.assertRaises(SystemExit):
            self.run_client(parent / 'stamped.pdf')
        self.stamp.assert_called_once()
        self.assertFalse(parent.exists())
        self.assertNotIn('No API request was sent', self.stderr.getvalue())

    def test_parent_becoming_read_only_after_preflight_fails_without_retry(self):
        self.require_real_permissions()
        parent = self.root / 'destination'
        parent.mkdir()

        def remove_write_permission(*args, **kwargs):
            parent.chmod(0o500)
            return self.expected, self.digest

        self.stamp.side_effect = remove_write_permission
        try:
            with self.assertRaises(SystemExit):
                self.run_client(parent / 'stamped.pdf')
            self.stamp.assert_called_once()
            self.assertEqual(list(parent.iterdir()), [])
            self.assertNotIn('No API request was sent', self.stderr.getvalue())
        finally:
            parent.chmod(0o700)

    def test_partial_write_failure_removes_only_new_output(self):
        real_write = os.write
        writes = 0

        def fail_after_partial_write(descriptor, data):
            nonlocal writes
            writes += 1
            if writes == 1:
                return real_write(descriptor, data[:3])
            raise OSError('fictional write failure')

        with patch.object(client.os, 'write', side_effect=fail_after_partial_write):
            with self.assertRaises(client.ClientError):
                client.save_new(self.output, self.expected)
        self.assertEqual(list(self.root.iterdir()), [self.source])

    def test_cleanup_preserves_substituted_output_inode(self):
        replacement = self.root / 'replacement.pdf'
        replacement.write_bytes(b'concurrent replacement')

        def replace_then_fail(descriptor, data):
            os.replace(replacement, self.output)
            raise OSError('fictional write failure after replacement')

        with patch.object(client.os, 'write', side_effect=replace_then_fail):
            with self.assertRaises(client.ClientError):
                client.save_new(self.output, self.expected)
        self.assertEqual(self.output.read_bytes(), b'concurrent replacement')
        self.assertEqual(self.source.read_bytes(), self.original)


if __name__ == '__main__':
    unittest.main()
