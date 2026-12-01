# Offline PostgreSQL foundation / inventory-review assessment

- Attempt: `offline-review-20261116T161000Z`
- Host: `DESKTOP-1PEVDUF`
- Identity: `desktop-1pevduf\\ed`
- Worktree: `D:\Code\temuproductanlay-pg-foundation-20261115`
- Base/reviewed commit: `dd1ca17d55643718161143865fdda061a3645a30` (HEAD; review is against uncommitted worktree changes)
- Branch: `req/pg-foundation-20261115`
- Policy: offline only; no production data, no credentials, no `D:\TemuData`, no C:, no reset/overwrite/commit/push/merge/deploy, no production start

## Changed scope observed

Tracked modified:

- `apps/server/package.json`
- `apps/server/src/index.ts`
- `apps/web/src/App.tsx`
- `package-lock.json`
- `packages/shared/src/index.ts`

Untracked changed scope:

- `apps/server/src/pg-foundation/`
- `apps/web/src/api/pg-inventory-review.ts`
- `apps/web/src/pages/PgInventoryReviewPage.tsx`
- `apps/web/src/pages/pg-inventory-review-state.ts`
- `packages/shared/src/pg-inventory-review.ts`
- `artifacts/` (including this report)

No code repair was made. Existing user changes were preserved.

## Scripts inspected

Root: `build`, `start`, `test`, `typecheck`.

Server: `build`, `start`, `typecheck`, `test` (`vitest run --no-file-parallelism`).

Web: `build`, `typecheck`.

Shared: `build`, `typecheck`.

## Commands and exact results

1. `npm exec vitest run apps/server/src/pg-foundation --no-file-parallelism` — **exit 1**. PowerShell selected `npm.ps1`, which is blocked by the host execution policy.
2. `npm.cmd exec vitest run apps/server/src/pg-foundation --no-file-parallelism` — **exit 1**. Vitest reached startup but hit host `spawn EPERM`; no tests ran.
3. `npm.cmd run typecheck` — **exit 0**. Shared build, server typecheck, and web typecheck all passed.
4. `npm.cmd exec -- vitest run "apps/server/src/pg-foundation/*.test.ts" --pool=threads --poolOptions.threads.singleThread` — **exit 1**. No test files found for that filter; no code was changed.
5. Explicit foundation test-file invocation with `npm.cmd exec -- vitest run` and `--pool=threads --poolOptions.threads.singleThread` — **exit 1**. Vitest discovered 377 files but failed before collection with host `spawn EPERM` from Vite safe-realpath resolution; no tests ran.
6. `npm.cmd run build` — **exit 1**. Shared and server TypeScript builds completed; web `tsc -b` completed, then `vite build` failed loading config because esbuild hit host `spawn EPERM`.
7. Synthetic local Node assertion against `packages/shared/dist/pg-inventory-review.js` — **exit 0**. Valid text/int64 values passed and invalid/overflow values were rejected as expected.

No test command used PostgreSQL, external credentials, production `.env`, `DATA_DIR`, or `D:\TemuData`.

## Failure diagnosis

The failures are host confinement/process-launch failures, not reported TypeScript or application assertion failures:

- Vitest worker/Vite resolution: `Error: spawn EPERM`.
- Web build esbuild startup: `Error: spawn EPERM`.
- The first test attempt additionally used the disabled `npm.ps1` wrapper.

The only mechanical workaround attempted was using `npm.cmd` and a single-thread Vitest pool; Vite still requires a child process for path resolution, so the host limitation persisted. No source fix is justified or was made.

## Isolated server smoke-test safety

**Not safe to start with the current entrypoint.** `apps/server/src/index.ts` immediately calls `app.listen(config.port, config.host)`; the default host is `0.0.0.0`, not loopback. Its listener callback starts multiple background workers and schedulers. `config.ts` also loads `apps/server/.env` when present and defaults `DATA_DIR` to the workspace data directory. Therefore a smoke start could read environment/configuration or start non-review production integrations even if no request were sent.

The inventory-review route itself is guarded by authentication and administrator middleware, and its dedicated PostgreSQL pool is created only after feature/config validation. That does not make the whole current server entrypoint safe. No server was started.

## Remaining blockers

1. Host denies Node child-process spawning (`spawn EPERM`), preventing Vitest collection and Vite build completion.
2. No isolated loopback-only server harness/export exists; the current entrypoint binds all interfaces by default and starts background services.
3. PostgreSQL integration tests are intentionally not run because no isolated PostgreSQL service was requested or available; no production database was contacted.

## Preservation

The worktree remains uncommitted. No reset, overwrite, migration, deployment, production start, external credential use, C: access, or `D:\TemuData` access occurred in this assessment.
