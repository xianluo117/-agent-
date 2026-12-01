"""Offline PG SQL tests; never load env or connect to any database.

Dependencies are optional here so the legacy standard-library suite remains
usable. Skipped compile tests are NOT evidence of PostgreSQL execution.
"""
from contextlib import contextmanager
from datetime import datetime, timezone
import importlib.util
import io
from pathlib import Path
import unittest
from unittest.mock import MagicMock, patch

HAS_SA = importlib.util.find_spec('sqlalchemy') is not None
HAS_ALEMBIC = importlib.util.find_spec('alembic') is not None
if HAS_SA:
    import sqlalchemy as sa
    from sqlalchemy.dialects import postgresql
    from sqlalchemy.schema import CreateTable
    from selection_pipeline import pg_read, pg_schema
from selection_pipeline.query_contracts import Principal, ProductQuery


@unittest.skipUnless(HAS_SA, 'SQLAlchemy unavailable; no dependencies installed by tests')
class PgCompileTests(unittest.TestCase):
    def setUp(self):
        self.principal = Principal('u', frozenset({('org-a', 'shop-a'), ('org-b', 'shop-b')}),
                                   can_export=True, batches=frozenset({'allowed'}))

    def sql(self, statement):
        return str(statement.compile(dialect=postgresql.dialect(),
                                     compile_kwargs={'literal_binds': True}))

    def test_schema_is_pg_ddl_and_has_composite_foreign_keys(self):
        ddl = '\n'.join(self.sql(CreateTable(t)) for t in pg_schema.metadata.sorted_tables)
        self.assertIn('TIMESTAMP WITH TIME ZONE', ddl)
        self.assertIn('FOREIGN KEY(org_id, shop_id, product_id, generation)', ddl)
        self.assertIn('PRIMARY KEY (org_id, shop_id, batch_id, product_id)', ddl)
        self.assertEqual(len(pg_schema.metadata.tables), 5)

    def test_exact_tuple_and_batch_scope(self):
        sql = self.sql(pg_read.product_statement(self.principal, ProductQuery(batch_id='requested')))
        self.assertIn("products.org_id = 'org-a' AND selection_read.products.shop_id = 'shop-a'", sql)
        self.assertIn("products.org_id = 'org-b' AND selection_read.products.shop_id = 'shop-b'", sql)
        self.assertIn('EXISTS', sql)
        self.assertIn("batch_id IN ('allowed')", sql)
        self.assertIn("batch_id = 'requested'", sql)
        for key in ('org_id', 'shop_id'):
            self.assertIn(f'batch_memberships.{key} = selection_read.products.{key}', sql)

    def test_deny_empty_scope_and_empty_batches(self):
        self.assertIn('WHERE false', self.sql(pg_read.product_statement(Principal('u'), ProductQuery())))
        p = Principal('u', self.principal.scopes)
        self.assertIn('(1 != 1)', self.sql(pg_read.product_statement(p, ProductQuery())))

    def test_filter_values_bound_and_wildcards_escaped(self):
        query = ProductQuery(q="x%' OR 1=1 --")
        compiled = pg_read.product_statement(self.principal, query).compile(dialect=postgresql.dialect())
        self.assertNotIn(query.q, str(compiled))
        self.assertIn("x/%' OR 1=1 --", compiled.params.values())
        self.assertIn('ESCAPE', str(compiled))

    def test_all_batches_does_not_remove_tenant_scope(self):
        p = Principal('u', self.principal.scopes, batches=None)
        sql = self.sql(pg_read.product_statement(p, ProductQuery()))
        self.assertNotIn('EXISTS', sql)
        self.assertIn('products.org_id', sql)

    def test_reject_non_pg_and_bad_pool_bounds_before_driver_load(self):
        with self.assertRaises(ValueError):
            pg_read.create_read_engine('sqlite://')
        with self.assertRaises(ValueError):
            pg_read.create_read_engine('postgresql+psycopg://localhost/test', pool_size=0)

    def repository(self):
        repo = object.__new__(pg_read.PgReadRepository)
        connection = MagicMock()
        calls = []
        @contextmanager
        def snapshot():
            calls.append('snapshot')
            yield connection
        repo._snapshot = snapshot
        return repo, connection, calls

    def test_list_count_rows_share_snapshot_and_predicate(self):
        repo, conn, calls = self.repository()
        conn.scalar.return_value = 0
        conn.execute.return_value.mappings.return_value = []
        result = repo.list_products(self.principal, ProductQuery())
        self.assertEqual((result.total, result.items), (0, ()))
        self.assertEqual(calls, ['snapshot'])
        count_sql = self.sql(conn.scalar.call_args.args[0])
        list_sql = self.sql(conn.execute.call_args.args[0])
        self.assertEqual(count_sql.split('WHERE ')[1], list_sql.split('WHERE ')[1].split(' ORDER BY')[0])

    def test_detail_is_scoped_and_ambiguous_ids_fail_closed(self):
        repo, conn, calls = self.repository()
        conn.execute.return_value.mappings.return_value.all.return_value = [{}, {}]
        self.assertIsNone(repo.get_product(self.principal, 'same-id'))
        sql = self.sql(conn.execute.call_args.args[0])
        self.assertIn('EXISTS', sql)
        self.assertIn("products.id = 'same-id'", sql)
        self.assertIn('LIMIT 2', sql)

    def test_export_enforces_permission_limit_and_snapshot(self):
        repo, conn, calls = self.repository()
        with self.assertRaises(PermissionError):
            repo.export_products(Principal('u'), ProductQuery(), 5)
        with self.assertRaises(ValueError):
            repo.export_products(self.principal, ProductQuery(), 10001)
        self.assertEqual(calls, [])
        conn.execute.return_value.mappings.return_value = []
        repo.export_products(self.principal, ProductQuery(page=7), 5)
        sql = self.sql(conn.execute.call_args.args[0])
        self.assertIn('LIMIT 6', sql)
        self.assertNotIn('OFFSET', sql)
        self.assertIn('EXISTS', sql)
        self.assertEqual(calls, ['snapshot'])

    def test_batch_counts_frozen_tasks_not_current_product_generation(self):
        repo, conn, calls = self.repository()
        found = MagicMock()
        found.mappings.return_value.all.return_value = [{'org_id': 'org-a', 'shop_id': 'shop-a'}]
        states = MagicMock()
        states.all.return_value = [('unknown', 2), ('blocked', 1), ('success', 4)]
        conn.execute.side_effect = [found, states]
        conn.scalar.return_value = 3
        result = repo.batch_progress(self.principal, 'allowed')
        self.assertEqual((result.products, result.tasks), (3, 7))
        self.assertEqual(result.states['unknown'], 2)
        sql = self.sql(conn.execute.call_args_list[1].args[0])
        self.assertIn('batch_memberships.generation = selection_read.generation_tasks.generation', sql)
        self.assertNotIn('selection_read.products', sql)
        self.assertEqual(calls, ['snapshot'])

    def test_batch_permission_denied_without_connection(self):
        repo, conn, calls = self.repository()
        self.assertIsNone(repo.batch_progress(self.principal, 'forbidden'))
        self.assertEqual(calls, [])

    def test_snapshot_sets_read_only_and_timeout(self):
        repo = object.__new__(pg_read.PgReadRepository)
        repo.engine = MagicMock()
        repo.statement_timeout_ms = 1234
        conn = repo.engine.connect.return_value.__enter__.return_value
        conn.execution_options.return_value = conn
        with repo._snapshot() as active:
            self.assertIs(active, conn)
        conn.execution_options.assert_called_once_with(isolation_level='REPEATABLE READ')
        conn.exec_driver_sql.assert_called_once_with('SET TRANSACTION READ ONLY')
        self.assertEqual(conn.execute.call_args_list[0].args[1], {'value': '1234'})
        conn.begin.return_value.__exit__.assert_called_once()


@unittest.skipUnless(HAS_SA and HAS_ALEMBIC, 'SQLAlchemy/Alembic unavailable')
class OfflineMigrationTests(unittest.TestCase):
    def test_offline_revision_emits_pg_sql_without_connection(self):
        from alembic.config import Config
        from alembic import command
        output = io.StringIO()
        cfg = Config(str(Path(__file__).parent / 'alembic.ini'), output_buffer=output)
        cfg.attributes['url'] = 'postgresql+psycopg://offline.invalid/compile_only'
        with patch('sqlalchemy.create_engine', side_effect=AssertionError('no engine offline')):
            command.upgrade(cfg, 'head', sql=True)
        sql = output.getvalue()
        self.assertIn('CREATE SCHEMA selection_read', sql)
        self.assertIn('0001_read_projection', sql)
        self.assertIn('TIMESTAMP WITH TIME ZONE', sql)
        self.assertNotIn('flow_products', sql)

    def test_missing_explicit_url_fails_closed(self):
        from alembic.config import Config
        from alembic import command
        cfg = Config(str(Path(__file__).parent / 'alembic.ini'), output_buffer=io.StringIO())
        with patch('sqlalchemy.create_engine', side_effect=AssertionError('no connection')):
            with self.assertRaises(ValueError):
                command.upgrade(cfg, 'head', sql=True)


if __name__ == '__main__':
    unittest.main()
