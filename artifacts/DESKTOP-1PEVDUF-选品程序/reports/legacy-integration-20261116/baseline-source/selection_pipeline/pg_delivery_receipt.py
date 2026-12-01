"""Explicit psycopg/Core receipt persistence; no DDL, discovery or delivery I/O.

Provision revision 0003 separately. ``instance_scope`` isolates deployments and
never replaces the legacy service/identity ``scope`` or changes idempotency keys.
Rows returned to the client retain all nine raw legacy fields; instance_scope is
only the tenth physical column and is not exposed as the logical scope.
The caller owns engine disposal and authorization; isolation is not authorization.
No method retries a transaction or POST. Unknown receipts remain unknown until an
explicit finish/reconciliation by the existing delivery client.
"""
from contextlib import contextmanager
import hashlib
import json

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.engine import make_url
from sqlalchemy.pool import QueuePool

from .autoexcel.delivery import DeliveryReceipt, _json, _text

COLUMNS = ('scope', 'operation_id', 'path', 'body', 'idempotency_key',
           'state', 'response', 'error', 'evidence')
metadata = sa.MetaData(schema='selection_receipts')
receipts = sa.Table('delivery_receipts', metadata,
    sa.Column('instance_scope', sa.Text, primary_key=True),
    *(sa.Column(name, sa.Text, primary_key=name in ('scope', 'operation_id'),
                nullable=name in ('response', 'error', 'evidence')) for name in COLUMNS))


def create_receipt_engine(url, *, pool_size=5, pool_timeout=5, statement_timeout_ms=5000):
    """Create a lazy bounded engine, without connecting or reading environment."""
    parsed = make_url(url)
    if parsed.drivername != 'postgresql+psycopg':
        raise ValueError('PostgreSQL psycopg3 URL required')
    if type(pool_size) is not int or not 1 <= pool_size <= 20 or not 0 < pool_timeout <= 30:
        raise ValueError('invalid pool bounds')
    if type(statement_timeout_ms) is not int or not 1 <= statement_timeout_ms <= 30000:
        raise ValueError('invalid statement timeout')
    return sa.create_engine(parsed, poolclass=QueuePool, pool_size=pool_size,
        max_overflow=0, pool_timeout=pool_timeout, hide_parameters=True,
        isolation_level='READ COMMITTED', connect_args={
            'connect_timeout': 5,
            'options': f'-c statement_timeout={statement_timeout_ms} '
                       '-c lock_timeout=5000 -c idle_in_transaction_session_timeout=10000'})


class ReceiptStore:
    """Legacy method contract, bound to an explicit engine and instance scope."""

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
            # A conflict wait must be followed by a fresh SELECT snapshot.
            conn = conn.execution_options(isolation_level='READ COMMITTED')
            with conn.begin():
                conn.execute(sa.text("SELECT set_config('statement_timeout', :value, true)"),
                             {'value': str(self.statement_timeout_ms)})
                conn.execute(sa.text("SELECT set_config('lock_timeout', '5000', true)"))
                conn.execute(sa.text("SELECT set_config('idle_in_transaction_session_timeout', '10000', true)"))
                yield conn

    @staticmethod
    def _receipt(row):
        return DeliveryReceipt(row['operation_id'], row['state'],
            json.loads(row['response']) if row['response'] else None, row['error'],
            json.loads(row['evidence']) if row['evidence'] else None)

    def _identity(self, scope, operation_id):
        return sa.and_(receipts.c.instance_scope == self.instance_scope,
                       receipts.c.scope == scope, receipts.c.operation_id == operation_id)

    def _get(self, conn, scope, operation_id):
        row = conn.execute(sa.select(*(receipts.c[name] for name in COLUMNS)).where(
            self._identity(scope, operation_id))).mappings().first()
        return dict(row) if row is not None else None

    def get(self, scope, operation_id):
        with self._transaction() as conn:
            return self._get(conn, scope, operation_id)

    def reserve(self, scope, operation_id, path, body, evidence=None):
        _text(operation_id, 128)  # Validate only: legacy does not strip the stored ID.
        serialized = _json(body)
        if len(serialized.encode()) > 256 * 1024:
            raise ValueError('交付请求超过下游256KB限制')
        key = hashlib.sha256((scope + '\n' + operation_id).encode()).hexdigest()
        with self._transaction() as conn:
            inserted = conn.execute(insert(receipts).values(
                instance_scope=self.instance_scope, scope=scope, operation_id=operation_id,
                path=path, body=serialized, idempotency_key=key, state='intent',
                evidence=_json(evidence) if evidence else None
            ).on_conflict_do_nothing(index_elements=[
                receipts.c.instance_scope, receipts.c.scope, receipts.c.operation_id
            ]).returning(receipts.c.operation_id)).first()
            row = self._get(conn, scope, operation_id)
            if row is None:
                raise ValueError('原回执已变化，禁止覆盖')
            if row['path'] != path or row['body'] != serialized:
                raise ValueError('交付操作标识已用于其他请求')
        return row, inserted is not None

    def finish(self, scope, operation_id, state, response=None, error=None):
        """Legacy unconditional update, not a new state machine or CAS.

        Replaces state/response/error only; evidence/request remain unchanged.
        Arbitrary state strings are accepted as before. A missing row raises the
        legacy TypeError in _receipt; it is never inserted or silently invented.
        """
        with self._transaction() as conn:
            conn.execute(sa.update(receipts).where(self._identity(scope, operation_id)).values(
                state=state, response=_json(response) if response is not None else None, error=error))
        return self._receipt(self.get(scope, operation_id))

    def reconcile_batch(self, original, batch):
        evidence = json.loads(original['evidence']) if original['evidence'] else {}
        evidence['reconciliation'] = {
            'method': 'authenticated_get', 'batch_id': batch['id'],
            'original_state': original['state'], 'original_error': original['error'],
            'original_response': json.loads(original['response']) if original['response'] else None,
            'request_sha256': hashlib.sha256(original['body'].encode()).hexdigest(),
        }
        with self._transaction() as conn:
            changed = conn.execute(sa.update(receipts).where(
                self._identity(original['scope'], original['operation_id']),
                # Legacy guards current state, not original['state']; that value
                # is retained as reconciliation evidence, not a new precondition.
                receipts.c.state == 'unknown',
                *(receipts.c[name].is_not_distinct_from(original[name]) for name in
                  ('path', 'body', 'idempotency_key', 'response', 'error', 'evidence'))
            ).values(state='succeeded', response=_json({'batch': batch}), error=None,
                     evidence=_json(evidence))).rowcount
            if changed != 1:
                raise ValueError('原回执已变化，禁止覆盖')
        return self._receipt(self.get(original['scope'], original['operation_id']))
