# Offline code review: pg-foundation and inventory-review

- Host: `DESKTOP-1PEVDUF`
- Identity: `desktop-1pevduf\\ed`
- Worktree: `D:\Code\temuproductanlay-pg-foundation-20261115`
- Reviewed commit: `dd1ca17d55643718161143865fdda061a3645a30`
- Branch: `req/pg-foundation-20261115`
- Mode: offline/static only
- Prohibited access performed: none. `D:\TemuData`, production hosts/databases, C: data, credentials, external services, and server startup were not used.

## Exact source scope observed

Tracked modified paths:

- `apps/server/package.json`
- `apps/server/src/index.ts`
- `apps/web/src/App.tsx`
- `package-lock.json`
- `packages/shared/src/index.ts`

Untracked implementation/test scope:

- `apps/server/src/pg-foundation/` (foundation, migrations, inventory review, and public tests)
- `apps/web/src/api/pg-inventory-review.ts`
- `apps/web/src/pages/PgInventoryReviewPage.tsx`
- `apps/web/src/pages/pg-inventory-review-state.ts`
- `packages/shared/src/pg-inventory-review.ts`

No source paths were changed during this review. The only new paths from this review are this report and its manifest under the requested artifact directory.

## Checks and exit codes

1. `npm.cmd run typecheck` — **exit 0**. Shared build, server `tsc --noEmit`, and web `tsc -b` passed.
2. `git diff --check` — **exit 0**. No whitespace errors.
3. Direct Node synthetic assertions against built review modules — **exit 0**. Tested cursor HMAC encode/decode round trip, tampered cursor rejection, query parameter parsing, and synthetic dedicated PostgreSQL configuration validation. No connection was opened.
4. Prior Vitest attempts remain applicable evidence: `npm.cmd exec vitest ...` exited 1 with host `spawn EPERM`; explicit foundation test discovery/collection also exited 1 with `spawn EPERM`. They were not repeated because the host limitation is unchanged and the request prioritizes no-child-process checks.
5. Prior workspace build evidence remains applicable: shared/server TypeScript phases passed, while Vite/esbuild exited 1 with host `spawn EPERM`.

## Static findings

- Dedicated review configuration requires `PG_INVENTORY_REVIEW_ENABLED=true`, an explicit `PG_INVENTORY_REVIEW_DATABASE_URL`, and a 32-byte-or-longer cursor key. It does not fall back to generic `DATABASE_URL`/`PG*` configuration.
- Review transactions use `BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY`, statement/lock timeouts, rollback, and connection release handling.
- Review routes require both authentication and administrator middleware.
- Web API calls use same-origin fetch and abort signals; no external URL is embedded.
- Public foundation tests are mostly gated on `PG_FOUNDATION_TEST === 'synthetic-isolated'`; enabling them would require a deliberately isolated PostgreSQL service. Some tests construct a `Pool` but do not connect until test operations.
- `inventory-repair04-static.test.ts` explicitly says it is a test specification and not runtime-accepted under the denied fork environment; it was not run.
- No source reference to `D:\TemuData` was found in the pg-foundation scope.

## Smallest concrete blockers to a safe isolated run

1. **Host process confinement:** Vitest/Vite/esbuild require child-process spawning and fail with `spawn EPERM`; this prevents reliable runtime test collection and the web production build in this session.
2. **No isolated PostgreSQL instance:** The integration tests require a separately provisioned synthetic PostgreSQL service and would otherwise be unsafe. No database service was contacted.
3. **No safe server harness:** `apps/server/src/index.ts` immediately listens using `config.host`, whose default is `0.0.0.0`, and its callback starts unrelated workers/schedulers. `config.ts` loads `apps/server/.env` when present. Therefore the current entrypoint is not safe for a smoke run, even with no request sent.

The smallest safe next step is an environment-level change only: provide a host that permits the existing test runner's child processes and a dedicated synthetic PostgreSQL service, or add a separately reviewed loopback-only app factory/harness that does not load production `.env` or start background workers. No source edit is recommended from this offline evidence alone.

## Preservation

No reset, overwrite, ACL/profile/plugin change, migration, server start, production access, SQLite access, commit, push, merge, or deploy occurred. Pre-existing code changes remain uncommitted and intact.
