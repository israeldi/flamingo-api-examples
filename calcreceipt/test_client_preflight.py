"""Local first-request regression checks; no network or real credentials."""
import base64
from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('calcreceipt_client_under_test', HERE / 'client.py')
CLIENT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CLIENT)


class OutputPreflightTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.output = self.root / 'result.xlsx'
        self.report = self.root / 'report.json'
        self.expected_workbook = (HERE / 'demo' / 'calculated.xlsx').read_bytes()
        self.expected_report = json.loads((HERE / 'demo' / 'report.json').read_text())
        response = json.dumps({
            'report': self.expected_report,
            'workbook_base64': base64.b64encode(self.expected_workbook).decode('ascii'),
        }).encode('utf-8')
        self.opener = Mock()
        self.opener.open.return_value = io.BytesIO(response)
        transport = patch.object(CLIENT.urllib.request, 'build_opener', return_value=self.opener)
        transport.start()
        self.addCleanup(transport.stop)
        key = patch.dict(os.environ, {'RAPIDAPI_KEY': 'fictional-key-for-local-test'})
        key.start()
        self.addCleanup(key.stop)

    def run_client(self, output=None, report=None):
        self.stdout, self.stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(self.stdout), redirect_stderr(self.stderr):
            return CLIENT.main([
                str(HERE / 'sample.xlsx'), '--output', str(output or self.output),
                '--report', str(report or self.report),
            ])

    def assert_local_rejection(self, output=None, report=None):
        with self.assertRaises(SystemExit) as rejected:
            self.run_client(output, report)
        self.assertEqual(rejected.exception.code, 2)
        self.opener.open.assert_not_called()

    def test_missing_output_folder_stops_before_transport(self):
        self.assert_local_rejection(output=self.root / 'missing' / 'result.xlsx')
        self.assertIn('No API request was sent', self.stderr.getvalue())
        self.assertEqual(list(self.root.iterdir()), [])

    def test_missing_report_folder_stops_before_transport(self):
        self.assert_local_rejection(report=self.root / 'missing' / 'report.json')
        self.assertFalse(self.output.exists())
        self.assertEqual(list(self.root.iterdir()), [])

    def test_file_used_as_parent_stops_before_transport(self):
        parent = self.root / 'not-a-folder'
        parent.write_text('keep this file')
        self.assert_local_rejection(output=parent / 'result.xlsx')
        self.assertEqual(parent.read_text(), 'keep this file')

    def test_unwritable_parent_stops_before_transport(self):
        if os.name != 'posix' or os.geteuid() == 0:
            self.skipTest('This filesystem permission check needs a non-root POSIX user.')
        parent = self.root / 'read-only'
        parent.mkdir()
        parent.chmod(0o500)
        try:
            self.assert_local_rejection(report=parent / 'report.json')
            self.assertIn('writable existing output folders', self.stderr.getvalue())
            self.assertEqual(list(parent.iterdir()), [])
            self.assertFalse(self.output.exists())
        finally:
            parent.chmod(0o700)

    def test_same_destination_stops_before_transport(self):
        self.assert_local_rejection(report=self.output)

    def test_normalized_relative_alias_stops_before_transport(self):
        (self.root / 'subfolder').mkdir()
        previous = Path.cwd()
        try:
            os.chdir(self.root)
            self.assert_local_rejection(output=Path('result.xlsx'), report=Path('subfolder/../result.xlsx'))
        finally:
            os.chdir(previous)
        self.assertIn('same destination', self.stderr.getvalue())
        self.assertFalse(self.output.exists())

    def test_symlinked_parent_alias_stops_before_transport(self):
        alias = self.root / 'alias'
        try:
            alias.symlink_to(self.root, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest('Directory symlinks are unavailable in this environment.')
        self.assert_local_rejection(report=alias / self.output.name)
        self.assertIn('same destination', self.stderr.getvalue())
        self.assertFalse(self.output.exists())

    def test_existing_output_stays_unchanged(self):
        self.output.write_bytes(b'keep original output')
        self.assert_local_rejection()
        self.assertEqual(self.output.read_bytes(), b'keep original output')
        self.assertFalse(self.report.exists())

    def test_existing_report_stays_unchanged(self):
        self.report.write_text('keep original report')
        self.assert_local_rejection()
        self.assertEqual(self.report.read_text(), 'keep original report')
        self.assertFalse(self.output.exists())

    def test_dangling_output_symlink_stays_unchanged(self):
        target = self.root / 'absent-target'
        try:
            self.output.symlink_to(target)
        except (OSError, NotImplementedError):
            self.skipTest('Symlinks are unavailable in this environment.')
        self.assert_local_rejection()
        self.assertTrue(self.output.is_symlink())
        self.assertFalse(target.exists())

    def test_normal_success_saves_recorded_artifacts(self):
        self.assertEqual(self.run_client(), 0)
        self.assertEqual(self.opener.open.call_count, 1)
        self.assertEqual(self.output.read_bytes(), self.expected_workbook)
        self.assertEqual(json.loads(self.report.read_text()), self.expected_report)
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), ['report.json', 'result.xlsx'])

    def test_success_with_two_existing_folders(self):
        output_folder, report_folder = self.root / 'workbooks', self.root / 'reports'
        output_folder.mkdir()
        report_folder.mkdir()
        output, report = output_folder / 'result.xlsx', report_folder / 'report.json'
        self.assertEqual(self.run_client(output, report), 0)
        self.assertEqual(self.opener.open.call_count, 1)
        self.assertEqual(output.read_bytes(), self.expected_workbook)
        self.assertEqual(json.loads(report.read_text()), self.expected_report)
        self.assertEqual(list(output_folder.iterdir()), [output])
        self.assertEqual(list(report_folder.iterdir()), [report])

    def test_transport_failure_leaves_no_outputs_or_probes(self):
        self.opener.open.side_effect = TimeoutError('fictional timeout')
        self.assertEqual(self.run_client(), 1)
        self.assertEqual(self.opener.open.call_count, 1)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_file_created_after_preflight_is_not_overwritten(self):
        response = self.opener.open.return_value

        def concurrent_file(*args, **kwargs):
            self.output.write_bytes(b'created after preflight')
            return response

        self.opener.open.side_effect = concurrent_file
        with self.assertRaises(FileExistsError):
            self.run_client()
        self.assertEqual(self.opener.open.call_count, 1)
        self.assertEqual(self.output.read_bytes(), b'created after preflight')
        self.assertFalse(self.report.exists())


if __name__ == '__main__':
    unittest.main()
