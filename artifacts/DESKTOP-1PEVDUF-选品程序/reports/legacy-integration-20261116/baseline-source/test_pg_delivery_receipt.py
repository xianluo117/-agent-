"""Offline contract tests; SQLite execution is not PostgreSQL concurrency proof."""
from contextlib import contextmanager
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from selection_pipeline.autoexcel.delivery import ReceiptStore as LegacyStore
from selection_pipeline.pg_delivery_receipt import (
    COLUMNS, ReceiptStore, create_receipt_engine, metadata, receipts)


class OfflineStore(ReceiptStore):
    """Run Core statements locally, recording their actual PostgreSQL SQL."""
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


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.legacy = LegacyStore(Path(self.tmp.name) / 'receipt.sqlite')
        self.engine = sa.create_engine('sqlite://', execution_options={
            'schema_translate_map': {'selection_receipts': None}})
        self.addCleanup(self.engine.dispose)
        metadata.create_all(self.engine)
        self.pg = OfflineStore(self.engine)

    def test_reserve_equivalence_and_identity(self):
        args = ('original-scope', ' op ', '/batches', {'中文': [1, True]}, {'proof': '原始'})
        self.assertEqual(self.legacy.get('original-scope', ' op '), self.pg.get('original-scope', ' op '))
        a, changed = self.pg.reserve(*args)
        self.assertTrue(changed)
        self.assertEqual((a, changed), self.legacy.reserve(*args))
        self.assertEqual(set(a), set(COLUMNS))
        self.assertEqual(a['idempotency_key'], hashlib.sha256(b'original-scope\n op ').hexdigest())
        self.assertEqual(self.pg.reserve(*args[:-1], {'different': True}), self.legacy.reserve(*args[:-1], {'different': True}))
        for store in (self.pg, self.legacy):
            for path, body in (('/other', args[3]), (args[2], {'different': 1})):
                with self.assertRaisesRegex(ValueError, '其他请求'):
                    store.reserve(args[0], args[1], path, body)
        other = OfflineStore(self.engine, 'other')
        self.assertIsNone(other.get(args[0], args[1]))
        b, fresh = other.reserve(*args)
        self.assertTrue(fresh)
        self.assertEqual(a, b)
        sql = '\n'.join(str(s) for s in self.pg.statements)
        self.assertIn('ON CONFLICT (instance_scope, scope, operation_id) DO NOTHING RETURNING', sql)
        self.assertIn('selection_receipts.delivery_receipts', sql)

    def test_unknown_reserve_is_not_new_intent_or_retry(self):
        for store in (self.pg,self.legacy):
            store.reserve('s','unknown-op','/batches',{'x':1})
            store.finish('s','unknown-op','unknown',{'pending':True},'timeout')
            before=store.get('s','unknown-op')
            row,created=store.reserve('s','unknown-op','/batches',{'x':1})
            self.assertFalse(created);self.assertEqual(row,before)
            self.assertEqual(row['state'],'unknown')

    def test_finish_legacy_unconditional_semantics(self):
        for store in (self.pg, self.legacy):
            store.reserve('s', 'op', '/batches', {}, {'keep': 1})
        for state, response, error in (('unknown', {'diagnostic': 1}, 'timeout'),
                                        ('succeeded', {}, None), ('custom-state', None, 'x')):
            self.assertEqual(self.pg.finish('s', 'op', state, response, error),
                             self.legacy.finish('s', 'op', state, response, error))
            self.assertEqual(self.pg.get('s', 'op'), self.legacy.get('s', 'op'))
        for store in (self.pg, self.legacy):
            with self.assertRaises(TypeError):
                store.finish('s', 'missing', 'unknown')

    def test_reconcile_equivalence_with_null_and_nonnull_evidence(self):
        for number, evidence in enumerate((None, {'proof': '证据'})):
            op = str(number)
            for store in (self.pg, self.legacy):
                store.reserve('s', op, '/batches', {'name': '原始'}, evidence)
                store.finish('s', op, 'unknown', {'diagnostic': 'x'} if number else None,
                             'timeout' if number else None)
            batch = {'id': 'remote', 'opaque': 'unchanged'}
            self.assertEqual(self.pg.reconcile_batch(self.pg.get('s', op), batch),
                             self.legacy.reconcile_batch(self.legacy.get('s', op), batch))
            self.assertEqual(self.pg.get('s', op), self.legacy.get('s', op))
        sql = next(str(s) for s in self.pg.statements if str(s).startswith('UPDATE') and 'IS NOT DISTINCT FROM' in str(s))
        for name in ('path', 'body', 'idempotency_key', 'response', 'error', 'evidence'):
            self.assertIn(f'{name} IS NOT DISTINCT FROM', sql)

    def test_cas_rejects_each_concurrent_change(self):
        for field in ('state', 'path', 'body', 'idempotency_key', 'response', 'error', 'evidence'):
            with self.subTest(field=field):
                self.pg.reserve('s', field, '/batches', {})
                self.pg.finish('s', field, 'unknown')
                original = self.pg.get('s', field)
                with self.engine.begin() as conn:
                    conn.execute(sa.update(receipts).where(receipts.c.operation_id == field).values({field: '"new"'}))
                current = self.pg.get('s', field)
                with self.assertRaisesRegex(ValueError, '原回执已变化'):
                    self.pg.reconcile_batch(original, {'id': 'batch'})
                self.assertEqual(current, self.pg.get('s', field))

    def test_validation_before_transaction(self):
        for store in (self.pg, self.legacy):
            for operation, body in (('', {}), ('x' * 129, {}), ('op', {'n': float('nan')}),
                                     ('op', {'text': '中' * 100000})):
                with self.assertRaises(ValueError):
                    store.reserve('s', operation, '/batches', body)
        self.assertEqual([], self.pg.statements)

    def test_engine_is_lazy_bounded_and_transactions_have_timeouts(self):
        engine = create_receipt_engine('postgresql+psycopg://unused:unused@localhost/unused')
        self.addCleanup(engine.dispose)
        with patch.object(engine, 'connect', side_effect=AssertionError('constructor I/O')):
            store = ReceiptStore(engine, instance_scope='instance')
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
        self.assertEqual(engine.pool._max_overflow, 0)
        for url in ('sqlite://', 'postgresql://localhost/db'):
            with self.assertRaises(ValueError):
                create_receipt_engine(url)
        with self.assertRaises(ValueError):
            ReceiptStore(engine, instance_scope=' ')
        with self.assertRaises(ValueError):
            ReceiptStore(self.engine, instance_scope='x')

    def test_migration_is_separate_and_reversible_offline(self):
        from alembic.migration import MigrationContext
        from alembic.operations import Operations
        import io
        path = Path(__file__).parent / 'migrations/versions/0003_delivery_receipts.py'
        spec = importlib.util.spec_from_file_location('receipt_revision', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(module.down_revision, '0002_product_numbers')
        buffer = io.StringIO()
        ctx = MigrationContext.configure(dialect_name='postgresql', opts={'as_sql': True, 'output_buffer': buffer})
        with Operations.context(ctx):
            module.upgrade()
            module.downgrade()
        sql = buffer.getvalue()
        self.assertIn('PRIMARY KEY (instance_scope, scope, operation_id)', sql)
        self.assertIn('DROP SCHEMA selection_receipts', sql)
        self.assertNotIn('selection_business', sql)
        self.assertNotIn('CASCADE', sql)
        self.assertNotIn('GRANT', sql)


if __name__ == '__main__':
    unittest.main()
