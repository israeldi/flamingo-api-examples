"""Offline CreativePack output-path checks; no network or real credentials."""
from contextlib import redirect_stderr, redirect_stdout
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
import zipfile

import creativepack_optimize as client


class OutputPreflightTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.archive = self.root / 'sample.zip'
        with zipfile.ZipFile(self.archive, 'w') as archive:
            archive.writestr('index.html', '<p>Original fictional creative</p>')
        self.expected_output = self.archive.read_bytes()
        self.expected_report = {
            'status': 'within_budget',
            'output_sha256': hashlib.sha256(self.expected_output).hexdigest(),
        }
        self.output = self.root / 'optimized.zip'
        self.report = self.root / 'report.json'
        self.optimize = Mock(return_value=(self.expected_output, self.expected_report))
        processing = patch.object(client, 'optimize', self.optimize)
        processing.start()
        self.addCleanup(processing.stop)
        network = patch.object(client.http.client, 'HTTPSConnection',
                               side_effect=AssertionError('Tests must never use the network.'))
        self.network = network.start()
        self.addCleanup(network.stop)
        key = patch.dict(os.environ, {'RAPIDAPI_KEY': 'fictional-key-for-local-test'})
        key.start()
        self.addCleanup(key.stop)

    def run_client(self, output=None, report=None):
        args = ['creativepack_optimize.py', str(self.archive), '--budget-bytes', '150000',
                '--output', str(self.output if output is None else output),
                '--report', str(self.report if report is None else report)]
        self.stdout, self.stderr = io.StringIO(), io.StringIO()
        with patch.object(sys, 'argv', args), redirect_stdout(self.stdout), redirect_stderr(self.stderr):
            return client.main()

    def assert_local_rejection(self, output=None, report=None):
        with self.assertRaises(SystemExit) as rejected:
            self.run_client(output, report)
        self.assertEqual(rejected.exception.code, 1)
        self.optimize.assert_not_called()
        self.network.assert_not_called()

    def assert_folder_rejection(self, output=None, report=None):
        self.assert_local_rejection(output, report)
        self.assertIn('No API request was sent', self.stderr.getvalue())
        self.assertIn('writable existing output folders', self.stderr.getvalue())

    def test_missing_output_folder_stops_before_processing(self):
        self.assert_folder_rejection(output=self.root / 'missing' / 'optimized.zip')
        self.assertEqual(list(self.root.iterdir()), [self.archive])

    def test_missing_report_folder_stops_before_processing(self):
        self.assert_folder_rejection(report=self.root / 'missing' / 'report.json')
        self.assertEqual(list(self.root.iterdir()), [self.archive])

    def check_unwritable_folder(self, destination):
        if os.name != 'posix' or os.geteuid() == 0:
            self.skipTest('Real permission check requires a non-root POSIX user.')
        folder = self.root / 'read-only'
        folder.mkdir()
        folder.chmod(0o500)
        try:
            self.assert_folder_rejection(**{destination: folder / 'new-file'})
            self.assertEqual(list(folder.iterdir()), [])
            self.assertFalse(self.output.exists())
            self.assertFalse(self.report.exists())
        finally:
            folder.chmod(0o700)

    def test_unwritable_output_folder_stops_before_processing(self):
        self.check_unwritable_folder('output')

    def test_unwritable_report_folder_stops_before_processing(self):
        self.check_unwritable_folder('report')

    def test_regular_file_as_parent_stops_before_processing(self):
        parent = self.root / 'not-a-directory'
        parent.write_text('preserve this file')
        self.assert_folder_rejection(output=parent / 'optimized.zip')
        self.assertEqual(parent.read_text(), 'preserve this file')
        self.assertFalse(self.report.exists())

    def test_cyclic_parent_stops_before_processing(self):
        parent = self.root / 'loop'
        try:
            parent.symlink_to(parent, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest('Directory symlinks are unavailable.')
        self.assert_folder_rejection(report=parent / 'report.json')
        self.assertTrue(parent.is_symlink())
        self.assertFalse(self.output.exists())

    def test_same_destination_stops_before_processing(self):
        self.assert_local_rejection(report=self.output)
        self.assertEqual(list(self.root.iterdir()), [self.archive])

    def test_symlinked_parent_alias_stops_before_processing(self):
        alias = self.root / 'alias'
        try:
            alias.symlink_to(self.root, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest('Directory symlinks are unavailable.')
        self.assert_local_rejection(report=alias / self.output.name)
        self.assertFalse(self.output.exists())

    def test_existing_output_is_preserved(self):
        self.output.write_bytes(b'keep existing archive')
        self.assert_local_rejection()
        self.assertEqual(self.output.read_bytes(), b'keep existing archive')
        self.assertFalse(self.report.exists())

    def test_existing_report_is_preserved(self):
        self.report.write_text('keep existing report')
        self.assert_local_rejection()
        self.assertEqual(self.report.read_text(), 'keep existing report')
        self.assertFalse(self.output.exists())

    def test_dangling_output_symlink_is_preserved(self):
        target = self.root / 'absent-target'
        try:
            self.output.symlink_to(target)
        except (OSError, NotImplementedError):
            self.skipTest('Symlinks are unavailable.')
        self.assert_local_rejection()
        self.assertTrue(self.output.is_symlink())
        self.assertFalse(target.exists())

    def test_success_saves_both_outputs_without_probe_artifacts(self):
        self.assertIsNone(self.run_client())
        self.optimize.assert_called_once()
        self.network.assert_not_called()
        self.assertEqual(self.output.read_bytes(), self.expected_output)
        self.assertEqual(json.loads(self.report.read_text()), self.expected_report)
        self.assertEqual(sorted(p.name for p in self.root.iterdir()),
                         ['optimized.zip', 'report.json', 'sample.zip'])

    def test_success_with_two_existing_folders(self):
        output_folder, report_folder = self.root / 'archives', self.root / 'reports'
        output_folder.mkdir()
        report_folder.mkdir()
        output, report = output_folder / 'optimized.zip', report_folder / 'report.json'
        self.assertIsNone(self.run_client(output, report))
        self.optimize.assert_called_once()
        self.assertEqual(output.read_bytes(), self.expected_output)
        self.assertEqual(json.loads(report.read_text()), self.expected_report)
        self.assertEqual(list(output_folder.iterdir()), [output])
        self.assertEqual(list(report_folder.iterdir()), [report])

    def test_processing_failure_leaves_no_outputs_or_probes(self):
        self.optimize.side_effect = client.ClientError('Fictional processing failure')
        with self.assertRaises(SystemExit):
            self.run_client()
        self.optimize.assert_called_once()
        self.assertEqual(list(self.root.iterdir()), [self.archive])

    def test_output_created_after_preflight_is_not_overwritten(self):
        def concurrent_file(*args, **kwargs):
            self.output.write_bytes(b'created after preflight')
            return self.expected_output, self.expected_report
        self.optimize.side_effect = concurrent_file
        with self.assertRaises(SystemExit):
            self.run_client()
        self.optimize.assert_called_once()
        self.assertEqual(self.output.read_bytes(), b'created after preflight')
        self.assertFalse(self.report.exists())

    def test_report_created_after_preflight_preserves_report_and_cleans_own_output(self):
        def concurrent_file(*args, **kwargs):
            self.report.write_text('created after preflight')
            return self.expected_output, self.expected_report
        self.optimize.side_effect = concurrent_file
        with self.assertRaises(SystemExit):
            self.run_client()
        self.optimize.assert_called_once()
        self.assertEqual(self.report.read_text(), 'created after preflight')
        self.assertFalse(self.output.exists())

    def test_cleanup_preserves_substituted_output_inode(self):
        replacement = self.root / 'replacement.zip'
        replacement.write_bytes(b'concurrent replacement')
        original_open = os.open
        def substitute_before_report(path, *args, **kwargs):
            if Path(path) == self.report:
                os.replace(replacement, self.output)
                raise PermissionError('Fictional report creation failure')
            return original_open(path, *args, **kwargs)
        with patch.object(client.os, 'open', side_effect=substitute_before_report):
            with self.assertRaises(client.ClientError):
                client.save_new_outputs(self.output, self.report,
                                        self.expected_output, self.expected_report)
        self.assertEqual(self.output.read_bytes(), b'concurrent replacement')
        self.assertFalse(self.report.exists())


if __name__ == '__main__':
    unittest.main()
