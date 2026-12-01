"""Offline dialect/transaction contract tests, not live PG concurrency evidence."""
from datetime import datetime, timedelta, timezone
import importlib.util
import io
import unittest
from unittest.mock import MagicMock, patch

HAS_SA = importlib.util.find_spec('sqlalchemy') is not None
HAS_ALEMBIC = importlib.util.find_spec('alembic') is not None
if HAS_SA:
    import sqlalchemy as sa
    from sqlalchemy.dialects import postgresql
    from sqlalchemy.schema import CreateTable
    from sqlalchemy.pool import QueuePool
    from selection_pipeline import pg_product_number as pg


def result(row=None, rows=None):
    value = MagicMock()
    value.mappings.return_value.first.return_value = row
    value.mappings.return_value.all.return_value = rows
    return value


@unittest.skipUnless(HAS_SA, 'SQLAlchemy unavailable; no installs or live PG')
class PgProductNumberTests(unittest.TestCase):
    def setUp(self):
        self.engine = MagicMock()
        self.engine.dialect.name = 'postgresql'
        self.engine.dialect.driver = 'psycopg'
        self.engine.pool = QueuePool(lambda: None, pool_size=2, max_overflow=0, timeout=5)
        self.store = pg.ProductNumberStore(self.engine, scope='instance-a')
        self.conn = self.engine.connect.return_value.__enter__.return_value
        self.conn.execution_options.return_value = self.conn
        self.instant = datetime(2026, 11, 13, 18, tzinfo=timezone.utc)
        self.row = dict(zip(pg.COLUMNS, ('1688:a', 'old-a', '女式牛仔长裤', 'nsnzck',
            '28', 'nsnzck28-Y20261114AB123', '2026-11-14T02:00:00+08:00', '2026-11-14')))

    def sql(self, stmt):
        return str(stmt.compile(dialect=postgresql.dialect(), compile_kwargs={'literal_binds': True}))

    def replies(self, *rows):
        # Three local timeout settings and the advisory lock precede row statements.
        self.conn.execute.side_effect = [result()] * 4 + [result(row) for row in rows]

    def allocate(self, **kwargs):
        return self.store.allocate('1688:a', 'old-a', '女式牛仔长裤', '28.0',
            now=self.instant, **kwargs)

    def test_constructor_no_io_scope_required_and_bounded_pool(self):
        self.engine.connect.assert_not_called()
        for scope in ('', ' ', None):
            with self.assertRaises(ValueError):
                pg.ProductNumberStore(self.engine, scope=scope)
        with self.assertRaises(TypeError):
            pg.ProductNumberStore(self.engine)
        self.engine.pool._max_overflow = 1
        with self.assertRaises(ValueError):
            pg.ProductNumberStore(self.engine, scope='x')
        self.engine.connect.assert_not_called()

    def test_writer_engine_lazy_explicit_configuration(self):
        with patch.object(pg.sa, 'create_engine') as create:
            pg.create_number_engine('postgresql+psycopg://offline.invalid/compile_only')
            options = create.call_args.kwargs
            self.assertEqual(options['max_overflow'], 0)
            self.assertEqual(options['isolation_level'], 'READ COMMITTED')
            self.assertNotIn('read_only', options['connect_args']['options'])
            self.assertIn('lock_timeout', options['connect_args']['options'])
        for kwargs in ({'pool_size': 0}, {'pool_size': 21}, {'pool_timeout': 31},
                       {'statement_timeout_ms': 0}):
            with self.assertRaises(ValueError):
                pg.create_number_engine('postgresql+psycopg://offline.invalid/db', **kwargs)
        with self.assertRaises(ValueError):
            pg.create_number_engine('sqlite://')

    def test_scoped_text_schema(self):
        ddl = self.sql(CreateTable(pg.product_numbers))
        self.assertIn('selection_business.product_numbers', ddl)
        self.assertIn('PRIMARY KEY (scope, source_key)', ddl)
        self.assertIn('UNIQUE (scope, number)', ddl)
        self.assertIn('assigned_at TEXT NOT NULL', ddl)
        self.assertIn('export_date TEXT NOT NULL', ddl)
        self.assertEqual(len(pg.metadata.tables), 1)

    def test_allocate_beijing_legacy_output_and_no_update(self):
        self.replies(None, self.row)
        self.assertEqual(self.allocate(suffix_factory=lambda: 'AB123'), self.row)
        insert = self.conn.execute.call_args.args[0]
        sql = self.sql(insert)
        self.assertIn('ON CONFLICT DO NOTHING', sql)
        self.assertNotIn('DO UPDATE', sql)
        self.assertEqual(insert.compile().params, {'scope': 'instance-a', **self.row})
        self.conn.execution_options.assert_called_once_with(isolation_level='READ COMMITTED')
        self.conn.begin.return_value.__exit__.assert_called_once_with(None, None, None)
        select = self.sql(self.conn.execute.call_args_list[4].args[0])
        self.assertIn("scope = 'instance-a'", select)
        self.assertIn("source_key = '1688:a'", select)
        self.assertIn('pg_advisory_xact_lock', str(self.conn.execute.call_args_list[3].args[0]))

    def test_same_evidence_returns_frozen_row_without_suffix(self):
        self.replies(self.row)
        self.instant += timedelta(days=2)
        self.assertEqual(self.allocate(suffix_factory=lambda: self.fail('must not allocate')), self.row)
        self.assertEqual(self.conn.execute.call_count, 5)

    def test_changed_evidence_rolls_back(self):
        for key, changed in [('old_spu', 'different'), ('category_leaf', 'different'),
                             ('max_purchase_price', '29')]:
            self.conn.reset_mock()
            self.replies({**self.row, key: changed})
            with self.assertRaises(ValueError):
                self.allocate()
            self.assertIs(self.conn.begin.return_value.__exit__.call_args.args[0], ValueError)

    def test_collision_retry_and_exhaustion(self):
        self.replies(None, None, self.row)
        suffixes = iter(['AAAAA', 'AB123'])
        self.assertEqual(self.allocate(suffix_factory=lambda: next(suffixes)), self.row)
        self.conn.reset_mock()
        self.replies(None, *([None] * 1000))
        factory = MagicMock(return_value='AAAAA')
        with self.assertRaisesRegex(RuntimeError, '碰撞'):
            self.allocate(suffix_factory=factory)
        self.assertEqual(factory.call_count, 1000)
        self.assertIs(self.conn.begin.return_value.__exit__.call_args.args[0], RuntimeError)

    def test_write_budgets_and_identity_validation(self):
        with self.assertRaises(ValueError):
            self.store.allocate(None, 'old', '女式牛仔长裤', '28')
        self.engine.connect.assert_not_called()
        self.replies(None)
        with patch.object(pg, 'monotonic', side_effect=[0, 31]):
            with self.assertRaises(TimeoutError):
                self.allocate()
        self.conn.execute.side_effect = None
        with patch.object(pg, 'monotonic', side_effect=[0, 31]):
            with self.assertRaises(TimeoutError):
                self.store.import_rows([self.row])
        self.assertIs(self.conn.begin.return_value.__exit__.call_args.args[0], TimeoutError)

    def test_invalid_suffix_rolls_back(self):
        self.replies(None)
        with self.assertRaises(ValueError):
            self.allocate(suffix_factory=lambda: 'bad')
        self.assertEqual(self.conn.execute.call_count, 5)

    def test_lock_hash_stable_and_scope_separated(self):
        self.assertEqual(pg._lock_key('a', 'b'), pg._lock_key('a', 'b'))
        self.assertNotEqual(pg._lock_key('a', 'b'), pg._lock_key('c', 'b'))
        self.assertNotEqual(pg._lock_key('a:b', 'c'), pg._lock_key('a', 'b:c'))
        self.assertTrue(-(2**63) <= pg._lock_key('a', 'b') < 2**63)

    def test_import_preserves_raw_text_and_export_omits_scope(self):
        raw = {**self.row, 'source_key': ' 001 ', 'max_purchase_price': '028.00',
               'assigned_at': 'legacy raw timestamp', 'export_date': 'legacy date'}
        self.replies(raw)
        self.assertEqual(self.store.import_rows([raw]), 1)
        self.assertEqual(self.conn.execute.call_args.args[0].compile().params,
                         {'scope': 'instance-a', **raw})
        self.conn.execute.side_effect = [result()] * 3 + [result(rows=[raw])]
        self.assertEqual(self.store.export_rows(), [raw])
        sql = self.sql(self.conn.execute.call_args.args[0])
        self.assertIn("scope = 'instance-a'", sql)
        self.assertIn('ORDER BY', sql)
        self.assertNotIn('product_numbers.scope,', sql)

    def test_invalid_snapshot_and_duplicate_preflight_no_io(self):
        for rows in ([self.row, self.row], [self.row, {**self.row, 'source_key': 'b'}],
                     [{**self.row, 'scope': 'other'}], [{**self.row, 'old_spu': None}],
                     [{key: value for key, value in self.row.items() if key != 'number'}]):
            with self.assertRaises(ValueError):
                self.store.import_rows(rows)
        self.engine.connect.assert_not_called()

    def test_snapshot_bounds_fail_closed(self):
        consumed = []
        def snapshot():
            for i in range(5):
                consumed.append(i)
                yield {**self.row, 'source_key': str(i), 'number': str(i)}
        with self.assertRaisesRegex(ValueError, 'exceeds'):
            self.store.import_rows(snapshot(), max_rows=2)
        self.assertEqual(consumed, [0, 1, 2])
        self.engine.connect.assert_not_called()
        for bound in (0, 10001, True, '2'):
            with self.assertRaises(ValueError):
                self.store.export_rows(max_rows=bound)
        self.conn.execute.side_effect = [result()] * 3 + [result(rows=[self.row, self.row])]
        with self.assertRaisesRegex(ValueError, 'exceeds'):
            self.store.export_rows(max_rows=1)
        self.assertIn('LIMIT 2', self.sql(self.conn.execute.call_args.args[0]))

    def test_distinct_scope_used_for_same_source_and_number(self):
        other = pg.ProductNumberStore(self.engine, scope='instance-b')
        self.assertIn("scope = 'instance-b'", self.sql(other._select()))
        self.assertEqual(other._insert(self.row).compile().params['scope'], 'instance-b')
        self.assertEqual(self.store._insert(self.row).compile().params['scope'], 'instance-a')

    def test_import_conflict_rolls_back_all_prior_inserts(self):
        second = {**self.row, 'source_key': 'b', 'number': 'other-number'}
        self.conn.execute.side_effect = [result()] * 5 + [result(self.row), result(None)]
        with self.assertRaisesRegex(ValueError, 'conflicts'):
            self.store.import_rows([self.row, second])
        self.assertIs(self.conn.begin.return_value.__exit__.call_args.args[0], ValueError)
        self.assertEqual(self.conn.begin.call_count, 1)
        for call in self.conn.execute.call_args_list[-2:]:
            self.assertIn('ON CONFLICT DO NOTHING', self.sql(call.args[0]))

    @unittest.skipUnless(HAS_ALEMBIC, 'Alembic unavailable; no installs')
    def test_actual_migration_upgrade_downgrade_offline(self):
        from alembic import command
        from alembic.config import Config
        output = io.StringIO()
        cfg = Config('alembic.ini', output_buffer=output)
        cfg.attributes['url'] = 'postgresql+psycopg://offline.invalid/compile_only'
        command.upgrade(cfg, '0001_read_projection:0002_product_numbers', sql=True)
        ddl = output.getvalue()
        self.assertIn('CREATE SCHEMA selection_business', ddl)
        self.assertIn('PRIMARY KEY (scope, source_key)', ddl)
        self.assertIn('UNIQUE (scope, number)', ddl)
        self.assertNotIn('GRANT ', ddl)
        self.assertNotIn('CREATE TABLE selection_read', ddl)
        output.seek(0)
        output.truncate(0)
        command.downgrade(cfg, '0002_product_numbers:0001_read_projection', sql=True)
        ddl = output.getvalue()
        self.assertIn('DROP TABLE selection_business.product_numbers', ddl)
        self.assertIn('DROP SCHEMA selection_business', ddl)
        self.assertNotIn('CASCADE', ddl)
        self.assertNotIn('DROP SCHEMA selection_read', ddl)


if __name__ == '__main__':
    unittest.main()
