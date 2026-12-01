"""备份链离线回归；仅内存收据和临时文件，不访问飞书。"""

from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from selection_pipeline.handlers import backup_source
from selection_pipeline.storage import Storage


class Receipts:
    def __init__(self):
        self.rows = {}
        self.starts = []

    def backup_receipt(self, source):
        return deepcopy(self.rows.get(source))

    def start_backup(self, source, name, receipt):
        if source in self.rows:
            raise AssertionError('重复 start_backup')
        self.starts.append(source)
        self.rows[source] = {'name': name, 'receipt': deepcopy(receipt)}

    def finish_backup(self, source, receipt, error=None):
        self.rows[source].update(receipt=deepcopy(receipt), error=error)


class BackupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.previous = Path.cwd()
        os.chdir(self.temp.name)
        self.addCleanup(self.temp.cleanup)
        self.addCleanup(os.chdir, self.previous)
        self.storage = Receipts()
        self.source = Path('原始.xls')
        self.source.write_bytes(b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1\x00original')
        self.original = self.source.read_bytes()
        self.calls = []
        self.effects = {}
        self.addCleanup(patch.stopall)
        patch('selection_pipeline.feishu.Feishu._resolve_cli', return_value='mock-lark').start()
        patch('selection_pipeline.backup.subprocess.run', side_effect=self.cli).start()

    def cli(self, argv, **kwargs):
        self.calls.append(argv)
        command = argv[2]
        kind = argv[argv.index('--type') + 1] if '--type' in argv else None
        scenario = argv[argv.index('--scenario') + 1] if '--scenario' in argv else None
        key = (command, kind or scenario)
        effect = self.effects.pop(key, None)
        if isinstance(effect, BaseException):
            raise effect
        if callable(effect):
            return effect(argv)
        if effect is not None:
            data = effect
        elif command == '+upload':
            data = {'file_token': 'original-token'}
        elif command == '+import':
            data = {'ready': True, 'failed': False, 'token': kind + '-token'}
        elif command == '+task_result':
            data = {'ready': True, 'failed': False,
                    'file_token' if scenario == 'export' else 'token': 'recovered-token'}
        else:
            directory = Path(argv[argv.index('--output-dir') + 1])
            directory.mkdir(parents=True, exist_ok=True)
            (directory / argv[argv.index('--file-name') + 1]).write_bytes(b'xlsx-mock-content')
            data = {'ready': True, 'failed': False, 'file_token': 'xlsx-token'}
        return subprocess.CompletedProcess(argv, 0, json.dumps({'ok': True, 'data': data}), '')

    def backup(self):
        return backup_source(self.storage, self.source, '完整原始字段')

    def count(self, command, kind=None):
        return sum(argv[2] == command and (kind is None or
                   ('--type' in argv and argv[argv.index('--type') + 1] == kind))
                   for argv in self.calls)

    def test_export_success_without_ready(self):
        def exported(argv):
            directory = Path(argv[argv.index('--output-dir') + 1])
            (directory / argv[argv.index('--file-name') + 1]).write_bytes(b'xlsx-content')
            return subprocess.CompletedProcess(argv, 0, json.dumps({'ok': True, 'data': {
                'file_token': 'export-token', 'ticket': 'export-ticket', 'size_bytes': 12}}), '')
        self.effects[('+export', None)] = exported
        self.assertTrue(self.backup()['structured_import_completed'])
        self.assertEqual(self.count('+export'), 1)

    def test_default_xls_chain_and_reuse(self):
        result = self.backup()
        self.assertEqual(result['bitable_status'], 'imported_unverified')
        self.assertEqual(result['validation'], {'fields': 'not_verified', 'rows': 'not_verified'})
        self.assertFalse(result['structured_backup_completed'])
        self.assertTrue(result['structured_import_completed'])
        self.assertEqual([argv[2] for argv in self.calls], ['+import', '+export', '+import'])
        self.assertEqual(self.count('+import', 'sheet'), 1)
        self.assertEqual(self.count('+import', 'bitable'), 1)
        self.backup()
        self.assertEqual(len(self.calls), 3)
        self.assertEqual(len(self.storage.starts), 1)
        self.assertEqual(self.source.read_bytes(), self.original)
        artifact = result['receipt']['xlsx_artifact']
        self.assertTrue(artifact['path'].startswith('.selection_pipeline/backups/'))
        self.assertTrue(Path(artifact['path']).is_file())

    def test_xlsx_csv_direct_import(self):
        for extension in ('.xlsx', '.csv'):
            self.source = Path('源' + extension)
            self.source.write_bytes(b'data')
            result = self.backup()
            self.assertEqual(result['status'], 'succeeded')
        self.assertEqual(self.count('+import', 'sheet'), 0)
        self.assertEqual(self.count('+export'), 0)
        self.assertEqual(self.count('+import', 'bitable'), 2)

    def test_each_stage_unknown_without_ticket_blocks(self):
        for key in (('+import', 'sheet'), ('+export', None), ('+import', 'bitable')):
            with self.subTest(key=key):
                self.storage = Receipts()
                self.calls.clear()
                self.effects[key] = subprocess.TimeoutExpired('mock', 300)
                with self.assertRaises(RuntimeError):
                    self.backup()
                count = len(self.calls)
                with self.assertRaises(RuntimeError):
                    self.backup()
                self.assertEqual(len(self.calls), count)
                self.assertEqual(len(self.storage.starts), 1)
                self.assertEqual(next(iter(self.storage.rows.values()))['receipt']['status'], 'unknown')
                self.assertEqual(self.source.read_bytes(), self.original)

    def test_each_stage_terminal_failure_blocks(self):
        for key in (('+import', 'sheet'), ('+export', None), ('+import', 'bitable')):
            with self.subTest(key=key):
                self.storage = Receipts()
                self.calls.clear()
                self.effects[key] = {'ready': False, 'failed': True, 'ticket': 'failed-ticket'}
                with self.assertRaises(RuntimeError):
                    self.backup()
                count = len(self.calls)
                with self.assertRaises(RuntimeError):
                    self.backup()
                self.assertEqual(len(self.calls), count)
                self.assertEqual(next(iter(self.storage.rows.values()))['receipt']['status'], 'failed')

    def test_each_stage_ticket_resumes_without_creation(self):
        for key in (('+import', 'sheet'), ('+export', None), ('+import', 'bitable')):
            with self.subTest(key=key):
                self.storage = Receipts()
                self.calls.clear()
                self.effects[key] = {'ready': False, 'timed_out': True, 'ticket': 'existing-ticket'}
                with self.assertRaises(RuntimeError):
                    self.backup()
                before = sum(argv[2] == key[0] and (key[1] is None or
                             argv[argv.index('--type') + 1] == key[1]) for argv in self.calls)
                self.assertEqual(self.backup()['status'], 'succeeded')
                after = sum(argv[2] == key[0] and (key[1] is None or
                            ('--type' in argv and argv[argv.index('--type') + 1] == key[1]))
                            for argv in self.calls)
                self.assertEqual(before, after)
                query = next(argv for argv in self.calls if argv[2] == '+task_result')
                self.assertEqual(query[query.index('--ticket') + 1], 'existing-ticket')
                if key[0] == '+export':
                    self.assertEqual(query[query.index('--file-token') + 1], 'sheet-token')
                    self.assertEqual(self.count('+export-download'), 1)
                self.assertEqual(len(self.storage.starts), 1)

    def test_download_timeout_retries_only_same_artifact(self):
        self.effects[('+export', None)] = {'ready': False, 'ticket': 'export-ticket'}
        with self.assertRaises(RuntimeError):
            self.backup()
        self.effects[('+export-download', None)] = subprocess.TimeoutExpired('mock', 300)
        with self.assertRaises(RuntimeError):
            self.backup()
        self.assertEqual(self.backup()['status'], 'succeeded')
        self.assertEqual(self.count('+export'), 1)
        self.assertEqual(self.count('+import', 'sheet'), 1)
        self.assertEqual(self.count('+export-download'), 2)
        downloads = [argv for argv in self.calls if argv[2] == '+export-download']
        self.assertEqual(downloads[0], downloads[1])

    def test_source_and_artifact_changes_block(self):
        result = self.backup()
        artifact = Path(result['receipt']['xlsx_artifact']['path'])
        artifact.write_bytes(b'changed')
        count = len(self.calls)
        with self.assertRaises(RuntimeError):
            self.backup()
        self.assertEqual(len(self.calls), count)
        self.source.write_bytes(b'changed-source')
        with self.assertRaises(ValueError):
            self.backup()
        self.assertEqual(len(self.calls), count)

    def test_original_file_is_reused_without_key_collision(self):
        with patch.dict(os.environ, {'LARK_CLI_PATH': 'mock-lark'}):
            original = backup_source(self.storage, self.source, '保真备份', 'original-file')
            self.assertEqual(original['original_file_status'], 'succeeded')
            result = self.backup()
            self.assertEqual(result['receipt']['original_file']['file_token'], 'original-token')
            again = backup_source(self.storage, self.source, '保真备份', 'original-file')
            self.assertTrue(again['reused'])
            self.assertEqual(self.count('+upload'), 1)
            self.assertEqual(len(self.storage.rows), 2)
            self.assertNotEqual(self.storage.starts[0], self.storage.starts[1])
            self.assertEqual(self.source.read_bytes(), self.original)

    def test_eight_xls_sources_are_serial_and_unchanged(self):
        sources = []
        for index in range(8):
            self.source = Path(str(index) + '.xls')
            content = self.original + str(index).encode()
            self.source.write_bytes(content)
            sources.append((self.source, content))
            self.assertEqual(self.backup()['status'], 'succeeded')
        self.assertEqual(self.count('+import', 'sheet'), 8)
        self.assertEqual(self.count('+import', 'bitable'), 8)
        self.assertEqual(len(self.storage.starts), 8)
        for source, content in sources:
            self.assertEqual(source.read_bytes(), content)

    def test_query_timeout_keeps_ticket_and_does_not_recreate(self):
        self.effects[('+import', 'sheet')] = {'ready': False, 'ticket': 'known-ticket'}
        with self.assertRaises(RuntimeError):
            self.backup()
        self.effects[('+task_result', 'import')] = subprocess.TimeoutExpired('mock', 300)
        with self.assertRaises(RuntimeError):
            self.backup()
        self.assertEqual(self.backup()['status'], 'succeeded')
        self.assertEqual(self.count('+import', 'sheet'), 1)
        queries = [argv for argv in self.calls if argv[2] == '+task_result']
        self.assertEqual(queries[0], queries[1])

    def test_error_envelope_and_malformed_output_do_not_recreate(self):
        for stdout, stderr in (('[]', ''), ('', json.dumps({
                'ok': False, 'error': {'message': 'permission denied'}}))):
            with self.subTest(stdout=stdout):
                self.storage = Receipts()
                self.calls.clear()
                self.effects[('+import', 'sheet')] = lambda argv: subprocess.CompletedProcess(
                    argv, 1, stdout, stderr)
                with self.assertRaises(RuntimeError):
                    self.backup()
                with self.assertRaises(RuntimeError):
                    self.backup()
                self.assertEqual(len(self.calls), 1)

    def test_process_interruption_after_write_intent_blocks(self):
        self.effects[('+import', 'sheet')] = KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            self.backup()
        with self.assertRaises(RuntimeError):
            self.backup()
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(len(self.storage.starts), 1)

    def test_storage_unknown_status_in_memory(self):
        storage = Storage(':memory:')
        self.addCleanup(storage.close)
        receipt = {'version': 1, 'kind': 'bitable_import', 'status': 'unknown'}
        storage.start_backup('bitable:test', 'test', receipt)
        storage.finish_backup('bitable:test', receipt, '等待查询')
        self.assertEqual(storage.backup_receipt('bitable:test')['status'], 'unknown')


if __name__ == '__main__':
    unittest.main()
