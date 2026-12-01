"""Offline SQLite contracts/PG compilation only; not live PG concurrency proof."""
from contextlib import contextmanager
import importlib.util
import io
import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from selection_pipeline.pg_backup_receipt import (
    BackupReceiptStore, COLUMNS, create_receipt_engine, metadata, receipts)
from selection_pipeline.storage import Storage


class OfflineStore(BackupReceiptStore):
    def __init__(self, engine, instance_scope='test'):
        self.engine, self.instance_scope = engine, instance_scope
        self.statements = []

    @contextmanager
    def _transaction(self):
        with self.engine.begin() as conn:
            owner = self
            class Recorder:
                def execute(self, stmt, *args):
                    owner.statements.append(stmt.compile(dialect=postgresql.dialect()))
                    return conn.execute(stmt, *args)
            yield Recorder()


class BackupReceiptTests(unittest.TestCase):
    def setUp(self):
        self.legacy = Storage(':memory:')
        self.addCleanup(self.legacy.close)
        self.engine = sa.create_engine('sqlite://', execution_options={
            'schema_translate_map': {'selection_backups': None}})
        self.addCleanup(self.engine.dispose)
        metadata.create_all(self.engine)
        self.pg = OfflineStore(self.engine)
        for module in ('selection_pipeline.storage', 'selection_pipeline.pg_backup_receipt'):
            clock = patch(module + '.now', return_value='2026-11-16T00:00:00+00:00')
            clock.start()
            self.addCleanup(clock.stop)

    def assert_same(self, source):
        self.assertEqual(self.pg.backup_receipt(source), self.legacy.backup_receipt(source))
        legacy = self.legacy.db.execute('SELECT * FROM backup_receipts WHERE source=?', (source,)).fetchone()
        self.assertEqual(self.pg.get(source), dict(legacy) if legacy else None)

    def test_start_raw_decoded_duplicate_contract(self):
        self.assert_same('missing')
        for index, value in enumerate((None, {}, [], False, {'中文': [1, True]})):
            source = str(index)
            for store in (self.pg, self.legacy):
                self.assertIsNone(store.start_backup(source, '原始名称', value))
            self.assert_same(source)
            self.assertEqual(set(self.pg.get(source)), set(COLUMNS))
            self.assertEqual(self.pg.get(source)['status'], 'running')
            before = self.pg.get(source)
            for store in (self.pg, self.legacy):
                with self.assertRaisesRegex(ValueError, '禁止重复创建'):
                    store.start_backup(source, 'changed', {'different': True})
            self.assert_same(source)
            self.assertEqual(before, self.pg.get(source))
        sql = '\n'.join(str(stmt) for stmt in self.pg.statements)
        self.assertIn('ON CONFLICT (instance_scope, source) DO NOTHING RETURNING', sql)
        self.assertIn('selection_backups.backup_receipts', sql)

    def test_finish_status_precedence_and_missing_noop(self):
        for store in (self.pg, self.legacy):
            store.start_backup('s', 'keep-name', {'old': 1})
        cases = [({'version': 1, 'kind': 'bitable_import', 'status': state}, error)
                 for state in ('succeeded', 'failed', 'unknown', 'running', 'custom', None)
                 for error in (None, '', 'diagnostic')]
        cases += [(receipt, error) for receipt in ({}, {'status': 'unknown'},
                  {'version': 2, 'kind': 'bitable_import', 'status': 'unknown'},
                  {'version': 1, 'kind': 'original_file_upload', 'status': 'unknown'})
                  for error in (None, '', 'diagnostic')]
        for receipt, error in cases:
            with self.subTest(receipt=receipt, error=error):
                for store in (self.pg, self.legacy):
                    self.assertIsNone(store.finish_backup('s', receipt, error))
                    self.assertIsNone(store.finish_backup('absent', receipt, error))
                self.assert_same('s')
                self.assert_same('absent')
                self.assertEqual(self.pg.get('s')['name'], 'keep-name')
                for store in (self.pg, self.legacy):
                    with self.assertRaises(ValueError):
                        store.start_backup('s', 'same')

    def test_json_start_strict_finish_legacy_nan_and_invalid_input(self):
        for store in (self.pg, self.legacy):
            with self.assertRaises(ValueError):
                store.start_backup('nan', 'name', {'n': float('nan')})
            store.start_backup('s', 'name')
            store.finish_backup('s', {'n': float('nan')})
            with self.assertRaises(AttributeError):
                store.finish_backup('s', None)
        self.assertIsNone(self.pg.get('nan'))
        self.assertEqual(self.pg.get('s')['receipt'], '{"n": NaN}')
        self.assertEqual(self.pg.get('s')['receipt'], self.legacy.db.execute(
            'SELECT receipt FROM backup_receipts WHERE source=?', ('s',)).fetchone()[0])

    def test_instance_scope_covers_get_insert_update(self):
        other = OfflineStore(self.engine, 'other')
        self.pg.start_backup('same', 'first')
        self.assertIsNone(other.get('same'))
        self.assertIsNone(other.backup_receipt('same'))
        other.finish_backup('same', {}, 'not created')
        other.start_backup('same', 'second')
        original = self.pg.get('same')
        other.finish_backup('same', {'version': 1, 'kind': 'bitable_import', 'status': 'unknown'}, 'timeout')
        self.assertEqual(self.pg.get('same'), original)
        self.assertEqual(other.backup_receipt('same')['status'], 'unknown')
        for compiled in other.statements:
            sql = str(compiled)
            if sql.startswith(('SELECT', 'UPDATE')):
                self.assertIn('instance_scope =', sql)
                self.assertIn('source =', sql)
                self.assertIn('other', compiled.params.values())
        with self.engine.connect() as conn:
            self.assertEqual(conn.execute(sa.select(sa.func.count()).select_from(receipts)).scalar_one(), 2)

    def test_lazy_bounded_engine_and_transaction_settings(self):
        engine = create_receipt_engine('postgresql+psycopg://unused:unused@localhost/unused')
        self.addCleanup(engine.dispose)
        with patch.object(engine, 'connect', side_effect=AssertionError('constructor I/O')):
            store = BackupReceiptStore(engine, instance_scope='explicit')
        conn = Mock()
        conn.execution_options.return_value = conn
        conn.begin.return_value.__enter__ = Mock(return_value=None)
        conn.begin.return_value.__exit__ = Mock(return_value=False)
        with patch.object(engine, 'connect') as connect:
            connect.return_value.__enter__.return_value = conn
            with store._transaction():
                pass
        self.assertEqual(conn.execute.call_count, 3)
        conn.execution_options.assert_called_once_with(isolation_level='READ COMMITTED')
        sql = ' '.join(str(call.args[0]) for call in conn.execute.call_args_list)
        for setting in ('statement_timeout', 'lock_timeout', 'idle_in_transaction_session_timeout'):
            self.assertIn(setting, sql)
        self.assertEqual(engine.pool._max_overflow, 0)
        for scope in ('', ' ', None):
            with self.assertRaises(ValueError):
                BackupReceiptStore(engine, instance_scope=scope)
        for timeout in (0, 30001, True):
            with self.assertRaises(ValueError):
                BackupReceiptStore(engine, instance_scope='s', statement_timeout_ms=timeout)
        with self.assertRaises(ValueError):
            BackupReceiptStore(self.engine, instance_scope='s')
        for url in ('sqlite://', 'postgresql://localhost/unused'):
            with self.assertRaises(ValueError):
                create_receipt_engine(url)
        with patch.object(engine.pool, '_max_overflow', 1):
            with self.assertRaises(ValueError):
                BackupReceiptStore(engine, instance_scope='s')

    def test_migration_offline_separate_schema_no_cascade(self):
        from alembic.migration import MigrationContext
        from alembic.operations import Operations
        path = Path(__file__).parent / 'migrations/versions/0004_backup_receipts.py'
        spec = importlib.util.spec_from_file_location('backup_revision', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(module.revision, '0004_backup_receipts')
        self.assertEqual(module.down_revision, '0003_delivery_receipts')
        buffer = io.StringIO()
        context = MigrationContext.configure(dialect_name='postgresql', opts={
            'as_sql': True, 'output_buffer': buffer})
        with Operations.context(context):
            module.upgrade()
            module.downgrade()
        sql = buffer.getvalue()
        self.assertIn('PRIMARY KEY (instance_scope, source)', sql)
        self.assertIn('CREATE SCHEMA selection_backups', sql)
        self.assertIn('DROP TABLE selection_backups.backup_receipts', sql)
        self.assertIn('DROP SCHEMA selection_backups', sql)
        for forbidden in ('CASCADE', 'GRANT', 'selection_business', 'selection_receipts', 'CHECK'):
            self.assertNotIn(forbidden, sql)
        self.assertEqual(set(receipts.c.keys()), set(COLUMNS) | {'instance_scope'})


if __name__ == '__main__':
    unittest.main()
