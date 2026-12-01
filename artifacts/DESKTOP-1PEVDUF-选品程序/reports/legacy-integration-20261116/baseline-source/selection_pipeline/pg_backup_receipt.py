"""Explicit bounded PostgreSQL backup receipts; provision revision 0004 separately.

No DDL, environment discovery, remote calls or retries. The caller owns engine
lifetime and authorization; instance isolation is not authorization. All six
legacy fields remain text (including raw JSON and timestamp); instance_scope is
physical isolation only and is not added to the legacy decoded receipt result.
"""
from contextlib import contextmanager
import json

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.pool import QueuePool

from .pg_delivery_receipt import create_receipt_engine
from .storage import now

COLUMNS = ('source', 'name', 'status', 'receipt', 'error', 'updated_at')
metadata = sa.MetaData(schema='selection_backups')
receipts = sa.Table('backup_receipts', metadata,
    sa.Column('instance_scope', sa.Text, primary_key=True),
    *(sa.Column(name, sa.Text, primary_key=name == 'source',
                nullable=name in ('receipt', 'error')) for name in COLUMNS))


class BackupReceiptStore:
    """Storage's three backup methods, bound to an explicit engine and scope."""

    def __init__(self, engine, *, instance_scope, statement_timeout_ms=5000):
        if not isinstance(instance_scope, str) or not instance_scope.strip():
            raise ValueError('explicit nonempty instance_scope required')
        if engine.dialect.name != 'postgresql' or engine.dialect.driver != 'psycopg':
            raise ValueError('PostgreSQL psycopg3 engine required')
        if (not isinstance(engine.pool, QueuePool) or not 1 <= engine.pool.size() <= 20
                or engine.pool._max_overflow != 0 or not 0 < engine.pool.timeout() <= 30):
            raise ValueError('bounded QueuePool required; use create_receipt_engine')
        if type(statement_timeout_ms) is not int or not 1 <= statement_timeout_ms <= 30000:
            raise ValueError('invalid statement timeout')
        self.engine = engine
        self.instance_scope = instance_scope
        self.statement_timeout_ms = statement_timeout_ms

    @contextmanager
    def _transaction(self):
        with self.engine.connect() as conn:
            conn = conn.execution_options(isolation_level='READ COMMITTED')
            with conn.begin():
                conn.execute(sa.text("SELECT set_config('statement_timeout', :value, true)"),
                             {'value': str(self.statement_timeout_ms)})
                conn.execute(sa.text("SELECT set_config('lock_timeout', '5000', true)"))
                conn.execute(sa.text("SELECT set_config('idle_in_transaction_session_timeout', '10000', true)"))
                yield conn

    def _identity(self, source):
        return sa.and_(receipts.c.instance_scope == self.instance_scope,
                       receipts.c.source == source)

    def get(self, source):
        """Return the six raw legacy fields, without decoding JSON."""
        with self._transaction() as conn:
            row = conn.execute(sa.select(*(receipts.c[name] for name in COLUMNS)).where(
                self._identity(source))).mappings().first()
            return dict(row) if row is not None else None

    def backup_receipt(self, source):
        saved = self.get(source)
        if saved is not None:
            saved['receipt'] = json.loads(saved['receipt']) if saved['receipt'] else None
        return saved

    def start_backup(self, source, name, receipt=None):
        serialized = json.dumps(receipt, ensure_ascii=False, allow_nan=False) if receipt is not None else None
        with self._transaction() as conn:
            inserted = conn.execute(insert(receipts).values(
                instance_scope=self.instance_scope, source=source, name=name,
                status='running', receipt=serialized, error=None, updated_at=now()
            ).on_conflict_do_nothing(index_elements=[
                receipts.c.instance_scope, receipts.c.source
            ]).returning(receipts.c.source)).first()
            if inserted is None:
                raise ValueError('该源文件已有导入记录，禁止重复创建；请通过 status 查看 receipt 并人工核对')

    def finish_backup(self, source, receipt, error=None):
        # Exact legacy precedence; unknown is not failure even with an error.
        # No state machine/CAS: missing rows are a no-op, never an insertion.
        status = (receipt['status'] if receipt.get('version') == 1
                  and receipt.get('kind') == 'bitable_import'
                  and receipt.get('status') in ('succeeded', 'failed', 'unknown')
                  else ('failed' if error else 'succeeded'))
        with self._transaction() as conn:
            conn.execute(sa.update(receipts).where(self._identity(source)).values(
                status=status, receipt=json.dumps(receipt, ensure_ascii=False),
                error=error, updated_at=now()))
