"""Explicitly configured PostgreSQL/psycopg3 read adapter; no DDL or env I/O.

The caller authenticates Principals and redacts Product DTOs with visible_product.
Use a SELECT-only DB role; transaction read-only is defense in depth, not grants.
Each call owns a short repeatable-read snapshot; snapshots do not span requests.
"""
from contextlib import contextmanager
from datetime import timezone

import sqlalchemy as sa
from sqlalchemy.engine import make_url
from sqlalchemy.pool import QueuePool

from .pg_schema import products, batches, memberships, tasks
from .query_contracts import Product, ProductPage, BatchProgress, ProductQuery


def create_read_engine(url, *, pool_size=5, pool_timeout=5, statement_timeout_ms=5000):
    """Lazy engine only: construction does not connect or migrate anything."""
    parsed = make_url(url)
    if parsed.drivername != 'postgresql+psycopg':
        raise ValueError('PostgreSQL psycopg3 URL required')
    if not 1 <= pool_size <= 20 or not 0 < pool_timeout <= 30:
        raise ValueError('invalid pool bounds')
    if not 1 <= statement_timeout_ms <= 30000:
        raise ValueError('invalid statement timeout')
    return sa.create_engine(parsed, poolclass=QueuePool, pool_size=pool_size,
        max_overflow=0, pool_timeout=pool_timeout, hide_parameters=True,
        isolation_level='REPEATABLE READ', connect_args={
            'connect_timeout': 5,
            'options': f'-c statement_timeout={statement_timeout_ms} '
                       '-c default_transaction_read_only=on '
                       '-c idle_in_transaction_session_timeout=10000'})


def scope_predicate(table, principal):
    # Do not factor these into independent org IN and shop IN predicates.
    return sa.or_(*(sa.and_(table.c.org_id == org, table.c.shop_id == shop)
                    for org, shop in sorted(principal.scopes))) if principal.scopes else sa.false()


def product_predicate(principal, query):
    clauses = [scope_predicate(products, principal)]
    if principal.batches is not None or query.batch_id:
        member = sa.select(1).select_from(memberships).where(
            memberships.c.org_id == products.c.org_id,
            memberships.c.shop_id == products.c.shop_id,
            memberships.c.product_id == products.c.id)
        if principal.batches is not None:
            member = member.where(memberships.c.batch_id.in_(sorted(principal.batches)))
        if query.batch_id:
            member = member.where(memberships.c.batch_id == query.batch_id)
        clauses.append(member.exists())
    if query.q:
        clauses.append(sa.or_(products.c.id == query.q,
                              products.c.title.contains(query.q, autoescape=True)))
    if query.category:
        clauses.append(products.c.category == query.category)
    if query.status:
        clauses.append(products.c.status == query.status)
    return sa.and_(*clauses)


def product_statement(principal, query):
    # Stable ordering even if IDs are reused in different tenants.
    return sa.select(products).where(product_predicate(principal, query)).order_by(
        products.c[query.sort], products.c.id, products.c.org_id, products.c.shop_id)


def _product(row):
    values = dict(row)
    values['updated_at'] = values['updated_at'].astimezone(timezone.utc).isoformat()
    return Product(**values)


class PgReadRepository:
    def __init__(self, engine, *, statement_timeout_ms=5000):
        if engine.dialect.name != 'postgresql' or engine.dialect.driver != 'psycopg':
            raise ValueError('PostgreSQL psycopg3 engine required')
        if not isinstance(engine.pool, QueuePool) or engine.pool.size() > 20:
            raise ValueError('bounded QueuePool required; use create_read_engine')
        # SQLAlchemy exposes overflow bounds only on QueuePool itself.
        if engine.pool._max_overflow != 0 or not 0 < engine.pool.timeout() <= 30:
            raise ValueError('bounded QueuePool required; use create_read_engine')
        if not 1 <= statement_timeout_ms <= 30000:
            raise ValueError('invalid statement timeout')
        self.engine = engine
        self.statement_timeout_ms = statement_timeout_ms

    @contextmanager
    def _snapshot(self):
        with self.engine.connect() as conn:
            conn = conn.execution_options(isolation_level='REPEATABLE READ')
            with conn.begin():
                conn.exec_driver_sql('SET TRANSACTION READ ONLY')
                conn.execute(sa.text("SELECT set_config('statement_timeout', :value, true)"),
                             {'value': str(self.statement_timeout_ms)})
                conn.execute(sa.text("SELECT set_config('idle_in_transaction_session_timeout', '10000', true)"))
                yield conn

    def list_products(self, principal, query):
        with self._snapshot() as conn:
            total = conn.scalar(sa.select(sa.func.count()).select_from(products).where(
                product_predicate(principal, query)))
            rows = conn.execute(product_statement(principal, query).limit(query.page_size)
                                .offset((query.page - 1) * query.page_size)).mappings()
            return ProductPage(tuple(_product(row) for row in rows), total)

    def get_product(self, principal, product_id):
        with self._snapshot() as conn:
            rows = conn.execute(product_statement(principal, ProductQuery()).where(
                products.c.id == product_id).limit(2)).mappings().all()
            # Contract provides no tenant identifier: ambiguous IDs fail closed.
            return _product(rows[0]) if len(rows) == 1 else None

    def export_products(self, principal, query, limit):
        if not principal.can_export:
            raise PermissionError('export not permitted')
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 10000:
            raise ValueError('invalid export limit')
        with self._snapshot() as conn:
            rows = conn.execute(product_statement(principal, query).limit(limit + 1)).mappings()
            return tuple(_product(row) for row in rows)

    def batch_progress(self, principal, batch_id):
        if principal.batches is not None and batch_id not in principal.batches:
            return None
        with self._snapshot() as conn:
            found = conn.execute(sa.select(batches).where(
                scope_predicate(batches, principal), batches.c.id == batch_id).limit(2)).mappings().all()
            if len(found) != 1:
                return None
            batch = found[0]
            restriction = sa.and_(memberships.c.org_id == batch['org_id'],
                memberships.c.shop_id == batch['shop_id'], memberships.c.batch_id == batch_id)
            product_count = conn.scalar(sa.select(sa.func.count()).select_from(memberships).where(restriction))
            joined = memberships.join(tasks, sa.and_(
                *(memberships.c[key] == tasks.c[key]
                  for key in ('org_id', 'shop_id', 'product_id', 'generation'))))
            states = dict(conn.execute(sa.select(tasks.c.state, sa.func.count()).select_from(joined)
                                      .where(restriction).group_by(tasks.c.state)).all())
            return BatchProgress(batch_id, product_count, sum(states.values()), states)
