# Attempt 06 — executable standalone CLI

All commands run from `D:\Code\xuanping-worktrees\catalog-20261117`.

## Dependency-free preview

```powershell
& 'D:\Code\xuanping\.venv\Scripts\python.exe' -B -m selection_pipeline.catalog_import import --file reports/catalog-import-gap-20261117/attempt-05/synthetic.json --org synthetic-org --shop synthetic-shop --mode dry-run
```

Preview does not read configuration, load dotenv, import PG drivers, open a network connection or write a database. Supplying `--config-env` on dry-run is rejected without reading it. Canonical legacy JSON/CSV rules and general file/row/field limits from attempt05 remain. After independent review, numeric product identities now have a catalog-specific 256-byte limit so they fit the composite PostgreSQL B-tree index; oversized identities are rejected per row with raw evidence retained. This storage bound is not a claim about vendor ID length. Normalizer version is now `legacy-source-v2-id-bound`: regenerate previews rather than reusing attempt05 preview IDs. Raw dianleida mapping remains unverified. Preview JSON contains raw business values: retain only in authorized artifacts, not public logs.

## Standalone PG configuration: explicit variable NAME only

PG commands now accept `--config-env CATALOG_TASK_CONFIG`. A trusted provisioning process must put a JSON object in that environment variable **in memory**, not in argv, a dotenv file, an A report bundle or a transcript. This CLI never loads `.env` or credential files.

The object has exactly four keys:

| Key | Required value |
|---|---|
| `version` | Integer `1` |
| `url` | A PostgreSQL SQLAlchemy psycopg URL, with explicit nonempty in-memory password, literal loopback host `127.0.0.1`, and unused non-default port. No URL query options. |
| `scopes` | Nonempty list of authorized `[org, shop]` string pairs. Requested CLI scope must appear exactly. This is trusted operator configuration, not user authentication. |
| `system_identifier` | Decimal string identifying the newly created task cluster from `pg_control_system()`. |

This first CLI provider deliberately only permits:

- Database `catalog_import_gap_20261117_a06`.
- Role `catalog_task_owner`.
- Port 1024–65535 except 5432.
- Actual server data directory `D:\Code\xuanping-worktrees\catalog-20261117\.catalog-pg-attempt06`.
- Matching actual server address, port, current database, current user and system identifier.

All ambient `PG*` variables are rejected before connection. A nonempty explicit password prevents implicit password-file fallback; TLS is disabled for this new loopback-only test cluster to avoid implicit client-certificate discovery. No URL, password or raw driver exception is printed. The CLI disposes the engine it creates. No production/general-purpose target support is claimed.

## Explicit schema initialization

After authorized creation of the new dedicated cluster and empty database, and secure environment injection:

```powershell
& 'D:\Code\xuanping-worktrees\dependency-repair-20261117\.venv\Scripts\python.exe' -B -m selection_pipeline.catalog_import init-task-schema --org org-a --shop shop-a --config-env CATALOG_TASK_CONFIG
```

This is an explicit task-only initializer, not an Alembic migration or implicit part of commit. It checks the actual cluster identity inside its transaction, refuses pre-existing application schemas or public relations/functions/types, then creates only `selection_catalog`. A second initialization fails instead of changing existing objects. The shared migration chain and existing services are untouched.

## Explicit commit and read commands

Use the preview ID and original-byte file SHA256 returned by a prior preview; placeholders below are identifiers, never credentials:

```text
python -B -m selection_pipeline.catalog_import import --file <controlled.json> --org org-a --shop shop-a --mode commit --preview <preview-id> --expected-file-sha256 <file-hash> --actor <operator-id> --config-env CATALOG_TASK_CONFIG
python -B -m selection_pipeline.catalog_import batch --org org-a --shop shop-a --id <batch-id> --config-env CATALOG_TASK_CONFIG
python -B -m selection_pipeline.catalog_import product --org org-a --shop shop-a --id <numeric-source-product-id> --config-env CATALOG_TASK_CONFIG
```

Product output is **immutable observation history, not active/current product projection or Web integration**. Scope alone is not authentication; this CLI is for the authorized task operator. The existing Python `main(argv, repository=...)` injection API is retained, but cannot be combined with `--config-env`.

## Opt-in isolated live validator

```powershell
& 'D:\Code\xuanping-worktrees\dependency-repair-20261117\.venv\Scripts\python.exe' -B tools/catalog_pg_live.py
# Default: no execution.

# Only after the recorded Windows runtime blocker is resolved through an
# authorized supported runtime; do not repeat initdb under the same failure:
& 'D:\Code\xuanping-worktrees\dependency-repair-20261117\.venv\Scripts\python.exe' -B tools/catalog_pg_live.py --execute --pg-bin 'D:\Program Files\PostgreSQL\18\bin'
```

The opt-in harness refuses an existing task data directory or prior live-run artifacts, initializes a new synthetic trust-auth cluster, chooses an unused loopback port, starts it with `pg_ctl`, and generates an in-memory synthetic password/configuration. It never borrows ERP credentials or existing PG data. It runs separate CLI processes for schema/preview/commit/repeat/query, two concurrent commits, hash mutation, org/shop isolation, and a second-chunk database-trigger fault to test rollback. It writes original command logs and a credential-free receipt, then stops only its own data-directory-bound server in `finally`. Failed cleanup cannot be reported as a pass. Stopped database files are retained locally, never added to the sync whitelist.

**This harness's live checks were NOT executed successfully here.** The actual initial `initdb` attempt failed at Windows restricted-token bootstrap (87 / re-exec 3), and removed its own failed directory. No server started; no port or PID was allocated; no existing service was touched. See `initdb.log` and `pg-runtime-blocker.json`. Offline harness tests are not live PG evidence.
