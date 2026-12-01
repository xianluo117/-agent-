"""Explicit PostgreSQL business persistence for frozen product numbers.

No environment lookup, DDL, source discovery, or automatic SQLite import. The
caller must authorize the opaque instance scope and any import/export snapshot.
Scopes are isolation keys, not an authentication mechanism. Provision a separate
least-privilege writer role externally; this module never grants privileges.
"""
from contextlib import contextmanager
from datetime import datetime
import hashlib
import json
import re
import secrets
import string
from time import monotonic
from typing import Protocol

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.engine import make_url
from sqlalchemy.pool import QueuePool

from .product_number import BEIJING, category_initials, price_text

COLUMNS = ('source_key', 'old_spu', 'category_leaf', 'category_prefix',
           'max_purchase_price', 'number', 'assigned_at', 'export_date')
metadata = sa.MetaData(schema='selection_business')
product_numbers = sa.Table('product_numbers', metadata,
    sa.Column('scope', sa.Text, primary_key=True),
    *(sa.Column(key, sa.Text, primary_key=(key == 'source_key'), nullable=False)
      for key in COLUMNS),
    sa.UniqueConstraint('scope', 'number', name='uq_product_numbers_scope_number'))


class NumberRepository(Protocol):
    def allocate(self, source_key, old_spu, category, max_purchase_price, *,
                 now=None, suffix_factory=None) -> dict: ...


def create_number_engine(url, *, pool_size=5, pool_timeout=5,
                         statement_timeout_ms=5000):
    """Create a lazy bounded psycopg writer engine; never connects here."""
    parsed = make_url(url)
    if parsed.drivername != 'postgresql+psycopg':
        raise ValueError('PostgreSQL psycopg3 URL required')
    if not 1 <= pool_size <= 20 or not 0 < pool_timeout <= 30:
        raise ValueError('invalid pool bounds')
    if not 1 <= statement_timeout_ms <= 30000:
        raise ValueError('invalid statement timeout')
    return sa.create_engine(parsed, poolclass=QueuePool, pool_size=pool_size,
        max_overflow=0, pool_timeout=pool_timeout, hide_parameters=True,
        isolation_level='READ COMMITTED', connect_args={
            'connect_timeout': 5,
            'options': f'-c statement_timeout={statement_timeout_ms} '
                       '-c lock_timeout=5000 '
                       '-c idle_in_transaction_session_timeout=10000'})


def _lock_key(scope, source_key):
    # Stable across Python processes; JSON tuple encoding avoids delimiter aliases.
    payload = json.dumps(['selection_business.product_numbers', scope, source_key],
                         ensure_ascii=True, separators=(',', ':')).encode('ascii')
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], 'big', signed=True)


class ProductNumberStore:
    def __init__(self, engine, *, scope, statement_timeout_ms=5000):
        if not isinstance(scope, str) or not scope.strip():
            raise ValueError('explicit nonempty instance scope required')
        if engine.dialect.name != 'postgresql' or engine.dialect.driver != 'psycopg':
            raise ValueError('PostgreSQL psycopg3 engine required')
        if (not isinstance(engine.pool, QueuePool) or not 1 <= engine.pool.size() <= 20
                or engine.pool._max_overflow != 0 or not 0 < engine.pool.timeout() <= 30):
            raise ValueError('bounded QueuePool required; use create_number_engine')
        if not 1 <= statement_timeout_ms <= 30000:
            raise ValueError('invalid statement timeout')
        self.engine = engine
        self.scope = scope
        self.statement_timeout_ms = statement_timeout_ms

    @contextmanager
    def _transaction(self):
        with self.engine.connect() as conn:
            # Advisory-lock wait must be followed by a fresh statement snapshot.
            conn = conn.execution_options(isolation_level='READ COMMITTED')
            with conn.begin():
                conn.execute(sa.text("SELECT set_config('statement_timeout', :value, true)"),
                             {'value': str(self.statement_timeout_ms)})
                conn.execute(sa.text("SELECT set_config('lock_timeout', '5000', true)"))
                conn.execute(sa.text("SELECT set_config('idle_in_transaction_session_timeout', '10000', true)"))
                yield conn

    def _lock(self, conn, source_key):
        conn.execute(sa.select(sa.func.pg_advisory_xact_lock(
            sa.bindparam('lock_key', type_=sa.BigInteger))),
            {'lock_key': _lock_key(self.scope, source_key)})

    def _select(self):
        return sa.select(*(product_numbers.c[key] for key in COLUMNS)).where(
            product_numbers.c.scope == self.scope)

    def _insert(self, row):
        # No UPDATE path: frozen evidence can never be overwritten on conflict.
        return insert(product_numbers).values(scope=self.scope, **row).on_conflict_do_nothing().returning(
            *(product_numbers.c[key] for key in COLUMNS))

    def allocate(self, source_key, old_spu, category, max_purchase_price, *, now=None, suffix_factory=None):
        if not isinstance(source_key, str) or not isinstance(old_spu, str):
            raise ValueError('source_key and old_spu must be text')
        leaf, prefix = category_initials(category)
        price = price_text(max_purchase_price)
        now = (now or datetime.now(BEIJING)).astimezone(BEIJING)
        alphabet = string.ascii_uppercase + string.digits
        factory = suffix_factory or (lambda: ''.join(secrets.choice(alphabet) for _ in range(5)))
        deadline = monotonic() + 30
        with self._transaction() as conn:
            self._lock(conn, source_key)
            existing = conn.execute(self._select().where(
                product_numbers.c.source_key == source_key)).mappings().first()
            if existing is not None:
                if (existing['old_spu'], existing['category_leaf'], existing['max_purchase_price']) != (old_spu, leaf, price):
                    raise ValueError('既有编号证据与本次类目或价格不一致，禁止重新编号')
                return dict(existing)
            for _ in range(1000):
                if monotonic() >= deadline:
                    raise TimeoutError('product number allocation budget exhausted')
                suffix = factory()
                if not re.fullmatch('[A-Z0-9]{5}', suffix):
                    raise ValueError('随机后缀必须为5位大写字母数字')
                row = dict(zip(COLUMNS, (source_key, old_spu, leaf, prefix, price,
                    f'{prefix}{price}-Y{now:%Y%m%d}{suffix}', now.isoformat(), now.date().isoformat())))
                assigned = conn.execute(self._insert(row)).mappings().first()
                if assigned is not None:
                    return dict(assigned)
            raise RuntimeError('货号碰撞重试次数耗尽')

    def import_rows(self, rows, *, max_rows=1000):
        """Atomically insert an authorized snapshot, without normalization/allocation.

        Supply mappings with exactly the eight legacy text columns. Duplicate IDs
        or numbers (including already-present scoped rows) fail the entire import.
        No timestamps, prices, identifiers, or legacy spelling are regenerated.
        """
        if isinstance(max_rows, bool) or not isinstance(max_rows, int) or not 1 <= max_rows <= 1000:
            raise ValueError('import max_rows must be between 1 and 1000')
        snapshot = []
        sources, numbers = set(), set()
        for source in rows:
            if len(snapshot) >= max_rows:
                raise ValueError('snapshot exceeds import max_rows; no rows imported')
            row = dict(source)
            if set(row) != set(COLUMNS) or any(not isinstance(row[key], str) for key in COLUMNS):
                raise ValueError('snapshot requires exactly eight raw text columns')
            if row['source_key'] in sources or row['number'] in numbers:
                raise ValueError('duplicate source_key or number in snapshot')
            sources.add(row['source_key'])
            numbers.add(row['number'])
            snapshot.append(row)
        deadline = monotonic() + 30
        with self._transaction() as conn:
            for source_key in sorted(sources):
                if monotonic() >= deadline:
                    raise TimeoutError('product number import budget exhausted')
                self._lock(conn, source_key)
            for row in snapshot:
                if monotonic() >= deadline:
                    raise TimeoutError('product number import budget exhausted')
                if conn.execute(self._insert(row)).mappings().first() is None:
                    raise ValueError('snapshot conflicts with existing scoped product number')
        return len(snapshot)

    def export_rows(self, *, max_rows=10000):
        """Return the caller-authorized scope's raw eight-column snapshot.

        One SELECT provides a consistent PostgreSQL statement snapshot. This is an
        explicit administrative transfer API, not a public/redacted read endpoint.
        """
        if isinstance(max_rows, bool) or not isinstance(max_rows, int) or not 1 <= max_rows <= 10000:
            raise ValueError('export max_rows must be between 1 and 10000')
        with self._transaction() as conn:
            rows = conn.execute(self._select().order_by(
                product_numbers.c.source_key).limit(max_rows + 1)).mappings().all()
            if len(rows) > max_rows:
                raise ValueError('scope exceeds export max_rows; snapshot not exported')
            return [dict(row) for row in rows]
