# Final read-only review: pg-foundation changes

- Worktree: `D:\Code\temuproductanlay-pg-foundation-20261115`
- Branch: `req/pg-foundation-20261115`
- Reviewed commit: `dd1ca17d55643718161143865fdda061a3645a30`
- Review mode: static/read-only; no production, `D:\TemuData`, C: user data, credentials, `.env`, external network, server startup, source edit, reset, commit, push, merge, or deploy

## Change summary

Tracked diff stat:

```text
apps/server/package.json     |   3 +
apps/server/src/index.ts     |   2 +
apps/web/src/App.tsx         |   3 +
package-lock.json            | 292 ++++++++++++++++++++++++++++++++++++++++++-
packages/shared/src/index.ts |   1 +
5 files changed, 298 insertions(+), 3 deletions(-)
```

Untracked implementation scope reviewed:

- `apps/server/src/pg-foundation/` (foundation, migrations, inventory review, tests)
- `apps/web/src/api/pg-inventory-review.ts`
- `apps/web/src/pages/PgInventoryReviewPage.tsx`
- `apps/web/src/pages/pg-inventory-review-state.ts`
- `packages/shared/src/pg-inventory-review.ts`

Existing artifacts/reports were used as evidence, including:

- `artifacts/pg-isolated-validation-20261117/report.md`
- `artifacts/pg-fixture-validation-20261117/report.md`
- `artifacts/pg-test-rerun-20261117/report.md`
- `artifacts/better-sqlite3-repair-20261117/report.md`

## Static findings

- **Types:** no obvious type defect. The latest recorded `npm.cmd run typecheck` exited 0 for shared/server/web.
- **Route wiring:** server mounts `/api/admin/pg-inventory-review`; batches/products route factories are present. Web API calls use the same-origin relative `/api/admin/pg-inventory-review/...` path and `credentials: 'same-origin'`.
- **Permission gates:** both review endpoints apply `requireAuthentication` and `requireAdministrator`; the web page route is admin-only.
- **Configuration isolation:** review config requires the dedicated `PG_INVENTORY_REVIEW_ENABLED`, `PG_INVENTORY_REVIEW_DATABASE_URL`, and cursor-key variables. It does not fall back to generic `DATABASE_URL`/`PG*`; pool creation is lazy and no connection occurs at module import.
- **Read-only transaction:** review queries use `BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY`, local statement/lock timeouts, rollback on failure, and client release handling.
- **Error mapping:** expected `ReviewError` values preserve status/code; unexpected failures map to HTTP 503 `DATABASE_UNAVAILABLE`; responses set `Cache-Control: no-store`.
- **Parameter/cursor validation:** allow-listed query keys, limit 1–50, bounded IDs/cursors, HMAC-SHA256 cursor signatures, `timingSafeEqual`, scope/sort/version/anchor validation.
- **Frontend state/calls:** abort controllers and request identity guards cover success, failure, and finally paths; same-origin API calls pass abort signals.
- **Schema/table names:** no obvious typo was found in the reviewed SQL/table identifiers by static inspection. Live PostgreSQL validation remains unavailable.

No clear, mechanically certain pg-foundation source defect was established. The missing `better-sqlite3` native binding was treated as an environment/test-harness blocker, not as a PostgreSQL source defect.

## Commands and results

- `git diff --stat` — **exit 0**.
- `git status --short --branch` — **exit 0**; original modified/untracked worktree state remains.
- `git diff --check` — **exit 0**.
- `npm.cmd run typecheck` — prior recorded **exit 0**; not repeated in this final static-only pass.
- `npm.cmd run build` — prior recorded **exit 0**; not repeated in this final static-only pass.
- Direct synthetic contract/config assertions — prior recorded **exit 0**; not repeated.
- Full `npm.cmd run test` — prior recorded **exit 1**, with 37 failed, 26 passed, 9 skipped files; primary error was absent `better-sqlite3` native binding. Not repeated as requested.
- PostgreSQL integration — not verified; Docker/local image/PG prerequisite was unavailable in the prior fixture slice and no real-PG pass is claimed.

The first attempted diff-check wrapper in this session had a PowerShell parenthesis typo and exited 1; the corrected command above exited 0. No file was changed by either command.

## Unverified items

- Live PostgreSQL migrations, constraints, query plans, transaction behavior, and route responses.
- PG integration suites gated by `PG_FOUNDATION_TEST=synthetic-isolated`.
- Full Vitest after native SQLite binding repair.
- Server smoke behavior; the current entrypoint is not safe for an isolated start because it defaults to `0.0.0.0`, loads `.env`, and starts unrelated workers.

## Preservation

No source/config/lockfile changes were made by this review. The worktree remains uncommitted and existing changes were not reset, overwritten, or removed.
