# Isolated PostgreSQL foundation validation

- Host: `DESKTOP-1PEVDUF`
- Worktree: `D:\Code\temuproductanlay-pg-foundation-20261115`
- Requirement: `pg-foundation-20261115`
- Branch: `req/pg-foundation-20261115`
- Reviewed commit: `dd1ca17d55643718161143865fdda061a3645a30`
- Mode: offline/static/synthetic-only
- Server started: **no**
- Production service/database, `D:\TemuData`, C: user data, credentials, external network, ACL/profile/plugin/system service changes: **none**
- Source changes made during this validation: **none**

## AGENTS and skills

`AGENTS.md` search in the worktree returned no files. No available skill matched this offline PostgreSQL validation task; the Windows ACL diagnostic skill was not applicable and was not invoked.

## PostgreSQL availability

Read-only local inspection found:

- `psql`, `pg_isready`, `pg_ctl`, `postgres`, `createdb`, and `dropdb`: not available through `Get-Command`/`where.exe`.
- `docker.exe`: present at `C:\Program Files\Docker\Docker\resources\bin\docker.exe`; it was not invoked.
- PostgreSQL Windows services: none found.
- Listening ports `5432`, `55440`, and `55441`: none found.
- Existing worktree path-name fixtures/data directories were found under `data\\temp\\pgexec-20261115-attempt-02`, `data\\temp\\pgexec-20261115-attempt-03-repair-round1`, and `data\\temp\\pgexec-20261115-attempt-04-repair-round2`, plus prior evidence/log paths under `artifacts\\requirements\\pg-foundation-20261115`. Their contents were not opened, and none was started or treated as a live PostgreSQL instance.

**Real PostgreSQL validation is blocked.** No service was started and no real-PG pass is claimed.

## Offline commands and exit codes

1. Local client/service/port inspection command using `Get-Command`, `where.exe`, `Get-Service`, and `Get-NetTCPConnection` — **exit 0** for the PowerShell command; no PostgreSQL client/service/listener found. `where.exe` individually reported no matching files.
2. `npm.cmd run typecheck` — **exit 0**. Shared build, server `tsc --noEmit`, and web `tsc -b --pretty false` passed.
3. `git diff --check` — **exit 0**.
4. Direct Node synthetic assertions — **exit 0**. Tested cursor HMAC round-trip and tamper rejection, request limit parsing, disabled feature rejection, and dedicated synthetic review configuration. No PostgreSQL connection was opened.
5. Existing Vitest evidence — prior equivalent attempts are recorded in `artifacts\\offline-code-review-20261117T0000Z\\report.md`; they exited **1** with host `spawn EPERM` during Vitest/Vite process/path handling. No repeat was made because the same host blocker was already established.
6. Existing build evidence — prior report records shared/server TypeScript success followed by Vite/esbuild `spawn EPERM`; no server was started.

## Static implementation review

Evidence paths reviewed:

- `apps/server/src/pg-foundation/inventory-review-config.ts`
- `apps/server/src/pg-foundation/inventory-review-contract.ts`
- `apps/server/src/pg-foundation/inventory-review-query.ts`
- `apps/server/src/pg-foundation/inventory-review-routes.ts`
- `apps/server/src/auth/middleware.ts`
- `apps/web/src/api/pg-inventory-review.ts`
- `apps/web/src/pages/PgInventoryReviewPage.tsx`
- `apps/web/src/pages/pg-inventory-review-state.ts`
- `apps/web/src/App.tsx`
- `apps/server/src/pg-foundation/*.test.ts`

Findings:

- **Configuration isolation:** review config requires `PG_INVENTORY_REVIEW_ENABLED=true`, explicit `PG_INVENTORY_REVIEW_DATABASE_URL`, and a cursor key of at least 32 bytes. It does not fall back to generic `DATABASE_URL` or `PG*` defaults. The database URL rejects query/hash parameters and template/default databases. Pool creation is lazy and does not connect at module load.
- **Read-only transaction:** review queries begin `REPEATABLE READ READ ONLY`, set statement timeout to 5 seconds and lock timeout to 1 second, commit successful reads, roll back failures, and release the client with broken-connection handling.
- **Authentication/admin gates:** both review routes apply `requireAuthentication` and `requireAdministrator`; the web route is also rendered only for an admin session.
- **Parameter validation:** query keys are allow-listed; limits are restricted to 1–50; IDs/cursors are bounded and text/int64 validation rejects malformed values.
- **Error mapping:** `ReviewError` status/code is returned; unexpected database failures map to `DATABASE_UNAVAILABLE` with HTTP 503; responses set `Cache-Control: no-store`.
- **Cursor/HMAC:** cursors carry version/mode/sort/scope/anchor, use HMAC-SHA256, compare signatures with `timingSafeEqual`, reject malformed/tampered/scope-mismatched tokens, and validate anchors.
- **Route/Web call:** server mounts `/api/admin/pg-inventory-review`; web calls same-origin relative endpoints with credentials and abort signals, with no external URL.

No clear, mechanically certain business-source defect was established by the offline evidence. No business source was edited.

## Unverified items / blockers

- PostgreSQL migrations, constraints, query plans, transaction behavior against a live isolated PostgreSQL engine, and end-to-end route responses remain unverified because no local PG client/service/listener is available.
- Full Vitest execution remains blocked by host `spawn EPERM`; existing test gates requiring `PG_FOUNDATION_TEST=synthetic-isolated` must not be enabled without a deliberately provisioned isolated PostgreSQL service.
- Server smoke testing remains unsafe: the current entrypoint defaults to `0.0.0.0`, loads `.env`, and starts unrelated background workers/schedulers. It was not started.

## Preservation

The worktree remains uncommitted. Existing modified/untracked implementation and test files were preserved. No reset, overwrite, service start, installation, ACL change, source edit, production access, commit, push, merge, or deployment occurred.
