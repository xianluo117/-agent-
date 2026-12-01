# Existing PostgreSQL migration audit — 20261117

## Scope and reviewed state

- Verified working directory: `D:\Code\temuproductanlay-pg-foundation-20261115` (exact case-sensitive PowerShell comparison succeeded).
- Branch: `req/pg-foundation-20261115`.
- reviewed_commit: `dd1ca17d55643718161143865fdda061a3645a30`.
- This is a **working-tree source audit**, including pre-existing uncommitted PG work, not a claim that the reviewed implementation is in HEAD.
- No matching session skill: browser, frontend design and unexpected ACL repair do not apply. Project `**/AGENTS.md` search returned none; `D:\AGENTS.md` and `D:\Code\AGENTS.md` were absent.
- Only this report and adjacent `manifest.json` are intentional project additions. No installation/download, Docker, application startup, test execution, service restart, configuration/source edit, database creation, or business write was performed. No .env, password/credential file, production dataset, D:\TemuData, or unrelated user-directory content was read. Authentication implementation source was inspected, not credentials. Service arguments were suppressed.

Initial and pre-artifact verification status:
```text
 M apps/server/package.json
 M apps/server/src/index.ts
 M apps/web/src/App.tsx
 M package-lock.json
 M packages/shared/src/index.ts
?? apps/server/src/pg-foundation/
?? apps/web/src/api/pg-inventory-review.ts
?? apps/web/src/pages/PgInventoryReviewPage.tsx
?? apps/web/src/pages/pg-inventory-review-state.ts
?? artifacts/
?? packages/shared/src/pg-inventory-review.ts
```
Existing edits were not reset, committed, deleted or overwritten. No baseline content hashes were captured before all inspections; status equality is not by itself a cryptographic proof of preservation. Manifest fingerprints reviewed files at audit completion.

## Actual PostgreSQL installation and runtime

| Evidence | Observed result |
|---|---|
| Windows service | `postgresql-x64-18`, Running, Auto, service PID **4940** |
| Parsed service executable (arguments withheld) | `D:\Program Files\PostgreSQL\18\bin\pg_ctl.exe` |
| Standard HKLM installed-program registry (native/WOW6432Node Uninstall queried) | DisplayName `PostgreSQL 18`, DisplayVersion `18.7-1`, InstallLocation `D:\Program Files\PostgreSQL\18` |
| Standard C-drive bin discovery | No installation found under the two C-drive PostgreSQL roots; registry/service locate the D-drive installation |
| Actual installed binaries | postgres.exe 10,325,624 bytes; psql.exe 664,184 bytes; pg_isready.exe 104,056 bytes, all under the D-drive bin above |
| Binary versions | All three report PostgreSQL **18.7**, each exit 0 |
| PATH resolution | postgres, psql and pg_isready not resolved; **this is not absence of installation** |
| Server process | PID **6232**, parent 4940, executable `D:\Program Files\PostgreSQL\18\bin\postgres.exe` |
| Other postgres PIDs | 5180, 2136, 6432, 6860, 6612, 7236, 7480, 7492, 7516; parent 6232 |
| Actual TCP listeners | PID **6232**, `0.0.0.0:5432` and `[::]:5432`, Listen |
| IPv4 readiness | `pg_isready -h 127.0.0.1 -p 5432 -t 3`: accepting connections, exit 0 |
| IPv6 readiness | `pg_isready -h ::1 -p 5432 -t 3`: accepting connections, exit 0 |

Wildcard listening is observed, not proof of external reachability: firewall and pg_hba access were not inspected. Binary version and readiness do not authenticate server SQL version or validate any application schema.

### Exact connection gap

Used installed `psql.exe -X -w` with explicit `host=127.0.0.1 port=5432 user=postgres dbname=postgres connect_timeout=3 sslmode=disable gssencmode=disable`, requesting `default_transaction_read_only=on` and `statement_timeout=3000`. Intended SQL was only `SELECT version(), current_database(), current_user, inet_server_addr(), inet_server_port();`.

Before that child-process probe, credential/service environment overrides were removed without reading their values; PGPASSFILE and PGSERVICEFILE were pointed to a verified nonexistent audit-local pathname. No password prompt, password file or startup psqlrc was used. Process-local environment changes were not persisted configuration edits.

**psql exit 2: `fe_sendauth: no password supplied`.** This explains the unsuccessful command: server was reached, but authentication prevented SQL execution. `postgres/postgres` was an explicit diagnostic candidate, not a verified application role/database. No database list, existing foundation schemas, grants, migration versions, or ERP data could be verified. The gap is an approved authentication mechanism and confirmed target role/database on the existing 5432 instance, not installation or an assumed port 55440. The review feature additionally needs its dedicated enable flag, connection URL and cursor key; only variable names in source were inspected, never their actual values.

## Module migration matrix (absolute paths and current source lines)

| Module | Concrete source evidence | Actual migration state |
|---|---|---|
| Package/start | `D:\Code\temuproductanlay-pg-foundation-20261115\package.json:10-15`; `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\package.json:6-12,18-25` | Root start delegates to server; dev is tsx watch src/index.ts; production is node dist/index.js; tests vitest run --no-file-parallelism. Both better-sqlite3 and pg/drizzle remain dependencies. |
| SQLite startup | `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\database\index.ts:185-203,205-231` | Creates directories, opens SQLite singleton, WAL/FK pragmas, automatically runs migrations outside background worker. SQLite is a live runtime dependency, not merely migration tooling. |
| API/startup workers | `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\index.ts:1,53-68,100-111` | PG review is mounted alongside existing auth, ERP and /api routes; existing sync/image/browser/Alibaba/Bitable startup remains. No backend-selection branch. |
| Authentication/users | `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\auth\auth-service.ts:13,99-127,135-185,221-244`; `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\auth\middleware.ts:3,28-59` | SQLite user queries/registration, sessions, user updates remain; PG guards reuse these. Authenticated review GET can touch SQLite session last_seen_at, so read-only PG query is not a globally write-free HTTP request. No HTTP request was sent. |
| Inventory live operations | `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\inventory\y2-inventory-service.ts:14,76-77,424-429,994` | SQLite singleton, sqlite_master checks, transaction/update and SQLite datetime operations remain. Not migrated live inventory CRUD. |
| ERP orders | `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\zhihou-erp\order-sync-service.ts:6,148-156,191-208,283`; `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\zhihou-erp\stock-pick-service.ts:11`; `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\zhihou-erp\inbound\service.ts:3` | Existing order sync transactions replace snapshots/insert orders and items in SQLite. Stock-pick/inbound still import SQLite singleton. Independent PG reservation code does not migrate these ERP flows. |
| Business import | `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\import\import-service.ts:12,173-256,307` | SQLite transactions replace import batches/daily metrics/replaced metrics and upsert products; separate from PG offline migration importer. |
| SQLite migrations | `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\database\index.ts:205-231` | Multi-user/shop/lifecycle/Alibaba/purchases/ERP/inbound/inventory migrations still run. Must not remove SQLite. |
| PG online review | `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\pg-foundation\inventory-review-routes.ts:7-22`; `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\pg-foundation\inventory-review-query.ts:6-27,50-69` | Only admin/authenticated GET /batches and /products. Explicit PG read-only transaction; frozen opening evidence, not live stock balance or CRUD. |
| PG feature configuration | `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\pg-foundation\inventory-review-config.ts:4-18` | Dedicated enable flag, URL/cursor key/default warehouse and lazy pool. This toggles an additive review feature, not the ERP backend. Runtime configuration presence was deliberately not read. |
| PG foundation mutation library | `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\pg-foundation\repository.ts:23-39,44-106` | Real transactional reserve/release/ship/count/legacy-confirm/reverse, binding history and recrawl snapshot writes are implemented independently. InventoryRepository callers found in tests, not production route/service construction. Not full product CRUD or ERP write support. |
| PG synthetic importer | `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\pg-foundation\import.ts:5-37` | Explicit synthetic-only importer with fingerprint/idempotency and balances/openings/events/ledger/outbox. Comment explicitly disclaims production SQLite importer. |
| PG offline inventory import | `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\pg-foundation\inventory-import.ts:29-36,38-158`; `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\pg-foundation\inventory-offline.ts:12-18,23-79` | Reviewed extraction-packet validation, restricted raw provenance, frozen hierarchy/opening publication, reconciliation and encrypted transport implemented. More than synthetic-only code, but offline/scoped, not ERP online write migration. Not executed. |
| PG migrations | `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\pg-foundation\migrate.ts:8-40`; `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\pg-foundation\migrations\0001_foundation.sql:1-98`; `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\pg-foundation\migrations\0003_inventory_slice.sql:2-55`; `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\pg-foundation\migrations\0005_inventory_evidence_access.sql:19-33`; `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\pg-foundation\migrations\0006_inventory_legacy_status.sql:1-8` | Six migrations listed, advisory lock/checksums/attempt ledger and per-migration transaction. Org-scoped balances, immutable evidence, restricted provenance/redaction/status views exist in source. Applied status on installed PG is unknown. |
| PG UI/shared | `D:\Code\temuproductanlay-pg-foundation-20261115\apps\web\src\App.tsx:63,161,255`; `D:\Code\temuproductanlay-pg-foundation-20261115\apps\web\src\pages\PgInventoryReviewPage.tsx:15-37`; `D:\Code\temuproductanlay-pg-foundation-20261115\apps\web\src\api\pg-inventory-review.ts:2-9`; `D:\Code\temuproductanlay-pg-foundation-20261115\packages\shared\src\pg-inventory-review.ts:1-22` | Admin read-only frozen-batch page, GET-only client, int64 string quantities; no edit/import/export/deduction controls or SQLite/mock fallback. |
| PG tests | `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\pg-foundation\foundation.test.ts:6-10,14-99`; `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\pg-foundation\repair.test.ts:6-14` | Explicit synthetic-isolated gate; migration, retry, constraints, concurrency, ledger and mutation tests. Some historical defaults are 55440; NOT used as this audit's connection default. Test source is not test-passing evidence. |

### Additional matrix rows: collection and existing tests

| Module | Absolute source evidence | Finding |
|---|---|---|
| Collection/ingestion | `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\temu-shops\traffic-sync-service.ts:12,232-247,407,484-535,926-969` | Imports SQLite singleton; traffic batch creation, lifecycle page SPU/SKC/SKU inserts, and traffic-page transaction writing products/import_replaced_metrics/daily_metrics remain SQLite. No literal collection directory exists; this finding uses actual traffic/lifecycle ingestion implementation rather than inventing a module name. |
| Collection projections | `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\bitable\projections\collect.ts:1-9` | Composes catalog/traffic/purchase projections; not evidence of PG migration. |
| Product management | `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\product-management\product-management-service.ts:17,742-764,803-812,828-870` | SQLite singleton and product/purchase-link/SPU/binding create/update transactions remain. |
| Existing SQLite tests | `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\database\migrations.test.ts:1-10,50-53`; `D:\Code\temuproductanlay-pg-foundation-20261115\apps\server\src\inventory\y2-inventory-service.test.ts:4-5,39-45` | Migration tests instantiate better-sqlite3 in memory and use PRAGMA table_info. Inventory tests import live singleton and create transaction fixtures; not PG parity tests and unsafe to run without separately approved isolation. |

A candidate `temu-shops/daily-sync-service.ts` search exited 2 because that file does not exist; filename discovery located actual traffic-sync-service.ts and the inspection continued there. This was a discovery miss, not an ignored execution failure.

### Critical code and implications

```ts
// database/index.ts:200-203,231
export const database: Database.Database = new Database(paths.database);
database.pragma("journal_mode = WAL");
database.pragma("foreign_keys = ON");
database.pragma("busy_timeout = 5000");
if (!backgroundConnection) runDatabaseMigrations();

// inventory-review-routes.ts:18-19
router.get('/batches',requireAuthentication,requireAdministrator,reviewHandler(false,deps));
router.get('/products',requireAuthentication,requireAdministrator,reviewHandler(true,deps));

// inventory-review-query.ts:8
await c.query('BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY');

// auth/auth-service.ts:181-185 (shared authentication side effect)
sampleSyncStage("auth.session.touch", () => database
  .prepare("UPDATE sessions SET last_seen_at = CURRENT_TIMESTAMP WHERE id = ?")
  .run(id));
```

PG review queries opening_entry at inventory-review-query.ts:67, not current balance. The UI explicitly warns that import-time quantities are not currently available inventory. Product-subtree queries enforce 10k per-child/20k aggregate/2MiB budgets and fail rather than silently truncate (:60-69). Repository writes lock organization and balance rows, validate idempotency hashes, update balances and atomically insert event/command_fact/ledger/outbox (repository.ts:23-39,49-90). These are substantive foundation implementations, but do not establish route-level ERP write support.

## Startup and test safety

`D:\Code\temuproductanlay-pg-foundation-20261115\tools\run-project.ps1:39-65` would stop existing project processes, potentially npm install, build and launch server/browser helper. It was read, not run. `D:\Code\temuproductanlay-pg-foundation-20261115\apps\web\package.json:6-10` uses Vite/tsc build. Neither build nor typecheck was run because these can emit files. The normal server entrypoint imports SQLite initialization and starts background workers; launching it would violate this audit's no-business-writes boundary. No application-level health/API claim is made.

## Command outcomes and limitations

| Command/tool group | Outcome |
|---|---|
| Exact cwd PowerShell check | success, no nonzero marker |
| git branch --show-current; git rev-parse HEAD; git status --porcelain=v1 | explicitly rechecked: each exit **0**; outputs above |
| Get-CimInstance Win32_Service/Win32_Process; registry Get-ItemProperty; Get-NetTCPConnection | success, service/binary/listener observations above; no raw command-line arguments printed |
| Three installed --version commands | **0**, **0**, **0** |
| IPv4/IPv6 pg_isready, explicit 5432 and timeout 3 | **0**, **0** |
| psql -X -w explicit local diagnostic connection | **2**, investigated: password required; no SQL executed; wrapper itself completed normally |
| Project AGENTS glob / ancestor Test-Path | no matching instructions; successful check |
| Root scripts directory discovery | glob exit **2**, directory absent, not a source failure; actual launcher found under tools |
| Audit output directory initial discovery | glob exit **2**, absent; explicit report/manifest Test-Path later both False; no pre-existing artifact overwritten |
| Subagent collection | one worker initially failed without result, resumed and returned evidence; PG worker completed; neither ran application/tests |

No credential/config inspection, authenticated SQL, database inventory, grants, live schema verification, tests, browser session, application build, or migration execution was performed. Therefore installed PostgreSQL is confirmed; migration deployment and successful application behavior are not. Absence of a production InventoryRepository caller is based on source search and route tracing, not a runtime instrumented proof. Tool-managed output spills are not audit-authored project artifacts and were not followed into unrelated directories.

Process note: the initial cwd tool call supplied the expected path rather than querying the prior cwd without a change; the user-provided runtime snapshot and subsequent exact comparison agreed. Several PowerShell tool invocations also included unnecessary sandbox mode/justification fields despite the requested omission; no escalation prompt occurred. These are procedural limitations, not claims of perfect instruction compliance.

## Next smallest action

Ask the owner to confirm the intended existing database and role on **127.0.0.1:5432** and authorize a secure authentication method outside this transcript. Then perform only a short-timeout, read-only metadata query to verify server/database/role, schema migration ledger and required read grants. Do not install PG, create a database, default to 55440, run foundation mutation tests, remove SQLite, or start the ERP in this round. Only after that separate confirmation should an isolated, explicitly authorized migration/application integration plan be proposed.

## Integrity

The adjacent manifest records reviewed_commit, report SHA-256 and byte length, reviewed source fingerprints and command exits. The report does not contain its own hash (avoids a self-referential digest). Manifest's own SHA-256/byte length are returned externally in the final response; it does not claim a self-hash.
