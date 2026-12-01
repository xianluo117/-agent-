# Read projection foundation (revision `0001_read_projection`)

This revision creates **five read-projection tables only** in `selection_read`.
It does not migrate any of the 26 legacy stores, import facts, provide a projector,
change writers, grant database privileges, retire old views, or enable a server.
`products` is a latest summary; `batch_memberships` records one frozen generation
per product per batch. Task counts join that generation, not the latest summary.
The future trusted projector must maintain generation records and preserve frozen
memberships. The read adapter never mutates them. Raw sources, rules and receipts
are deliberately absent from these public summary tables.

## Explicit offline review (no connection)

With separately approved dependencies already available, invoke Alembic in Python:

```python
from alembic import command
from alembic.config import Config

cfg = Config('alembic.ini')
cfg.attributes['url'] = 'postgresql+psycopg://offline.invalid/compile_only'
command.upgrade(cfg, 'head', sql=True)
```

No URL is read from the environment or INI. Online execution additionally requires
`cfg.attributes['allow_online'] = True` and an explicitly injected URL from an
authorized configuration provider. Do not enable that against production as part
of development or test discovery. Downgrade is destructive and explicit; it never
uses CASCADE. Roles/grants/TLS, production authorization and isolated integration
provisioning remain outside this revision.

## Reader configuration

Inject `create_read_engine(url)` into `PgReadRepository`. The helper is lazy and
uses psycopg3, a bounded pool with zero overflow, bounded checkout/connect timeouts,
and statement/idle transaction timeouts. Each operation opens a repeatable-read,
read-only transaction. List count and page share one snapshot; export materializes
at most `limit + 1` rows in one snapshot (hard ceiling 10,000 requested rows).
There is no cross-request snapshot token in the fixed contract. Export ignores
pagination and keeps the same filters, stable ordering and authorization scope.
A SELECT-only role is still mandatory: READ ONLY is not a replacement for grants.

Organization/shop pairs are ORed as exact tuples and ANDed with the allowed batch
membership restriction; an empty scope or empty batch grant denies access.
`batches=None` means unrestricted batches *within granted tuples*. Latest product
summaries may therefore display a generation newer than the batch membership;
progress explicitly uses frozen generations. IDs shared by multiple authorized
tenants cannot be disambiguated by the v1 detail/progress interface, so those calls
return None rather than picking an arbitrary tenant. `Product` is an internal DTO;
the caller must apply `visible_product` for public responses and exports.

## Verification limits

`py -3 -B -m unittest -v test_pg_read` compiles PostgreSQL SQL, mocks transaction
boundaries, and renders the actual Alembic revision offline when dependencies exist.
Missing dependencies yield explicit skips, not a passing PG integration claim.
No SQLite fallback is provided. Live PG integration/concurrency/role-denial checks
remain outstanding and require an explicitly authorized isolated test database;
these tests do not discover credentials or connect automatically.
