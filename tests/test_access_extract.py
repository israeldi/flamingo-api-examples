"""Offline regressions for Access response validation; no API calls."""
import copy
import csv
import io
import json
import unittest
from unittest.mock import Mock
import zipfile

import access_extract as client


def response_fixture(output_format='json', *, rows=None):
    """Build a fictional response using only fields consumed by the client."""
    rows = [['example']] if rows is None else rows
    table = {
        'id': 'table-0', 'name': 'Notes', 'rows': len(rows),
        'columns': [{'name': 'Memo'}],
    }
    if output_format == 'csv':
        table['csv_member'] = 'tables/0.csv'
    manifest = {
        'schema_version': '1.0', 'complete': True, 'format': output_format,
        'total_rows': len(rows), 'tables': [table],
    }
    actual = {'id': table['id'], 'name': table['name'], 'rows': rows}
    return {'manifest': manifest, 'tables': [actual]}


def encode_response(value):
    if value['manifest']['format'] == 'json':
        return json.dumps(value).encode('utf-8')
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
        archive.writestr('manifest.json', json.dumps(value['manifest']))
        for index, actual in enumerate(value['tables']):
            table = value['manifest']['tables'][index]
            stream = io.StringIO(newline='')
            writer = csv.writer(stream)
            writer.writerow([column['name'] for column in table['columns']])
            writer.writerows(actual['rows'])
            archive.writestr(table['csv_member'], stream.getvalue())
    return buffer.getvalue()


class AccessManifestResponseTests(unittest.TestCase):
    def test_accepts_json_values_without_coercion(self):
        rows = [[None], [''], ['12345678901234567890'], ['12.3400'],
                ['2026-12-06T14:30:00'], [True]]
        value = response_fixture(rows=rows)
        value['manifest']['tables'][0]['name'] = 'Résumé, "Notes"'
        value['tables'][0]['name'] = 'Résumé, "Notes"'
        self.assertEqual(client.verify_output(encode_response(value), 'json'),
                         value['manifest'])

    def test_accepts_empty_tables_and_empty_exports(self):
        for output_format in ('csv', 'json'):
            value = response_fixture(output_format, rows=[])
            with self.subTest(format=output_format, table_count=1):
                self.assertEqual(client.verify_output(encode_response(value), output_format),
                                 value['manifest'])
            value['tables'] = []
            value['manifest']['tables'] = []
            with self.subTest(format=output_format, table_count=0):
                self.assertEqual(client.verify_output(encode_response(value), output_format),
                                 value['manifest'])

    def test_preserves_scalar_table_id_compatibility(self):
        for output_format in ('csv', 'json'):
            for identity in ('', 't1', 0, -1, 1.5):
                value = response_fixture(output_format)
                value['manifest']['tables'][0]['id'] = identity
                value['tables'][0]['id'] = identity
                with self.subTest(format=output_format, identity=identity):
                    self.assertEqual(client.verify_output(encode_response(value), output_format),
                                     value['manifest'])

    def test_accepts_distinct_csv_tables_with_quoted_text(self):
        value = response_fixture('csv', rows=[['comma, quote " and\nnewline']])
        value['manifest']['tables'].append({
            'id': 'table-1', 'name': 'Empty notes', 'rows': 0,
            'columns': [{'name': 'Memo'}], 'csv_member': 'tables/1.csv',
        })
        value['tables'].append({'id': 'table-1', 'name': 'Empty notes', 'rows': []})
        self.assertEqual(client.verify_output(encode_response(value), 'csv'),
                         value['manifest'])

    def test_rejects_reused_csv_member_in_manifest(self):
        value = response_fixture('csv')
        second = copy.deepcopy(value['manifest']['tables'][0])
        second.update(id='table-1', name='Different table')
        value['manifest']['tables'].append(second)
        value['manifest']['total_rows'] = 2
        # Only one physical CSV: both manifest entries point to its same row.
        with self.assertRaises(client.ClientError):
            client.verify_output(encode_response(value), 'csv')

    def test_rejects_duplicate_table_ids(self):
        for output_format in ('csv', 'json'):
            value = response_fixture(output_format)
            second = copy.deepcopy(value['manifest']['tables'][0])
            second['name'] = 'Different table'
            if output_format == 'csv':
                second['csv_member'] = 'tables/1.csv'
            value['manifest']['tables'].append(second)
            value['manifest']['total_rows'] = 2
            value['tables'].append({'id': second['id'], 'name': second['name'],
                                    'rows': [['different']]})
            with self.subTest(format=output_format), self.assertRaises(client.ClientError):
                client.verify_output(encode_response(value), output_format)

    def test_accepts_integral_float_table_counts(self):
        for output_format in ('csv', 'json'):
            value = response_fixture(output_format)
            value['manifest']['tables'][0]['rows'] = 1.0
            with self.subTest(format=output_format):
                self.assertEqual(client.verify_output(encode_response(value), output_format),
                                 value['manifest'])

    def test_rejects_boolean_and_nonintegral_manifest_row_counts(self):
        for output_format in ('csv', 'json'):
            for declared in (True, 1.5):
                value = response_fixture(output_format)
                value['manifest']['tables'][0]['rows'] = declared
                with self.subTest(format=output_format, count=declared), self.assertRaises(client.ClientError):
                    client.verify_output(encode_response(value), output_format)

    def test_rejects_boolean_actual_id_that_equals_numeric_manifest_id(self):
        value = response_fixture()
        value['manifest']['tables'][0]['id'] = 1
        value['tables'][0]['id'] = True
        with self.assertRaises(client.ClientError):
            client.verify_output(encode_response(value), 'json')

    def test_accepts_equivalent_numeric_json_ids(self):
        value = response_fixture()
        value['manifest']['tables'][0]['id'] = 1
        value['tables'][0]['id'] = 1.0
        self.assertEqual(client.verify_output(encode_response(value), 'json'),
                         value['manifest'])

    def test_rejects_nonlist_json_rows_even_when_empty(self):
        for rows in ('', {}):
            value = response_fixture(rows=[])
            value['tables'][0]['rows'] = rows
            with self.subTest(rows=rows), self.assertRaises(client.ClientError):
                client.verify_output(encode_response(value), 'json')

    def test_rejects_invalid_column_containers_and_names(self):
        for columns in ('', {}, [None], [{'name': None}], [{'name': 123}]):
            value = response_fixture(rows=[])
            value['manifest']['tables'][0]['columns'] = columns
            with self.subTest(columns=columns), self.assertRaises(client.ClientError):
                client.verify_output(encode_response(value), 'json')

    def test_rejects_invalid_table_identities(self):
        for field, invalid in (('id', True), ('id', []), ('id', {}), ('id', None),
                               ('name', 1), ('name', None)):
            value = response_fixture(rows=[])
            value['manifest']['tables'][0][field] = invalid
            value['tables'][0][field] = invalid
            with self.subTest(field=field, value=invalid), self.assertRaises(client.ClientError):
                client.verify_output(encode_response(value), 'json')

    def test_rejects_json_row_width_and_total_mismatches(self):
        value = response_fixture(rows=[['first', 'extra']])
        with self.assertRaises(client.ClientError):
            client.verify_output(encode_response(value), 'json')
        value = response_fixture()
        value['manifest']['total_rows'] = 2
        with self.assertRaises(client.ClientError):
            client.verify_output(encode_response(value), 'json')


def csv_archive(field_characters, *, declared_rows=1):
    """Write bounded chunks so the size-limit case needs no large fixture."""
    manifest = {
        'schema_version': '1.0', 'complete': True, 'format': 'csv',
        'total_rows': declared_rows,
        'tables': [{
            'id': 'table-0', 'name': 'Notes', 'rows': declared_rows,
            'columns': [{'name': 'Memo'}], 'csv_member': 'tables/0.csv',
        }],
    }
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
        archive.writestr('manifest.json', json.dumps(manifest))
        with archive.open('tables/0.csv', 'w') as table:
            table.write(b'Memo\r\n')
            chunk = b'a' * 65536
            remaining = field_characters
            while remaining:
                amount = min(remaining, len(chunk))
                table.write(chunk[:amount])
                remaining -= amount
            table.write(b'\r\n')
    return buffer.getvalue(), manifest


class AccessCsvResponseTests(unittest.TestCase):
    def setUp(self):
        original = csv.field_size_limit()
        self.addCleanup(csv.field_size_limit, original)
        csv.field_size_limit(131072)

    def test_accepts_long_fields_within_output_budget_and_restores_parser_limit(self):
        for length in (131072, 131073, 200000):
            with self.subTest(field_characters=length):
                payload, expected = csv_archive(length)
                self.assertEqual(client.verify_output(payload, 'csv'), expected)
                self.assertEqual(csv.field_size_limit(), 131072)

    def test_restores_parser_limit_when_manifest_validation_fails(self):
        payload, _ = csv_archive(200000, declared_rows=2)
        csv.field_size_limit(4096)
        with self.assertRaisesRegex(client.ClientError, 'row count does not match'):
            client.verify_output(payload, 'csv')
        self.assertEqual(csv.field_size_limit(), 4096)

    def test_rejects_csv_member_beyond_32_mib_expanded_limit(self):
        self.assertEqual(client.MAX_OUTPUT, 32 * 1048576)
        payload, _ = csv_archive(32 * 1048576)
        with self.assertRaisesRegex(client.ClientError, 'Expanded ZIP exceeds'):
            client.verify_output(payload, 'csv')
        self.assertEqual(csv.field_size_limit(), 131072)

    def test_rejects_http_response_beyond_32_mib_before_parsing(self):
        response = Mock(status=200)
        response.getheader.side_effect = lambda name: {
            'Content-Encoding': 'identity', 'Content-Type': 'application/zip',
        }.get(name)
        response.read.side_effect = lambda maximum: b'x' * min(maximum, 32 * 1048576 + 1)
        connection = Mock()
        connection.getresponse.return_value = response
        with self.assertRaisesRegex(client.ClientError, '32 MiB client limit'):
            client.extract(b'fictional database', 'csv', 'fictional-test-key',
                           connection_factory=lambda *args, **kwargs: connection)
        connection.close.assert_called_once()


if __name__ == '__main__':
    unittest.main()
