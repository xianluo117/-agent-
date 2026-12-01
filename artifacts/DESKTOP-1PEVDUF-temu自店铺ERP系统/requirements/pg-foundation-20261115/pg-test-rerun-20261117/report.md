# Full project test/build rerun

- Host/worktree: `D:\Code\temuproductanlay-pg-foundation-20261115`
- Branch: `req/pg-foundation-20261115`
- Reviewed commit: `dd1ca17d55643718161143865fdda061a3645a30`
- Mode: offline only; no production, `D:\TemuData`, C: user data, credentials, external network, server startup, source edit, commit, push, merge, or deploy

## Baseline

1. `npm.cmd run typecheck` — **exit 0**. Shared build, server typecheck, and web typecheck completed.
2. Corrected `git diff --check` — **exit 0**.

The first attempted diff-check wrapper had a PowerShell missing-parenthesis typo and exited 1; it was corrected immediately. No files were changed by either command.

## Full Vitest command

Package-defined command:

```text
npm.cmd run test
```

Resolved scripts:

```text
npm run test -w @temu-analytics/server
vitest run --no-file-parallelism
```

Exit code: **1**.

Vitest completed collection/execution without host `spawn EPERM` in this full-access retry:

```text
Test Files  37 failed | 26 passed | 9 skipped (72)
Tests       87 failed | 155 passed | 100 skipped (342)
Duration    38.97s
```

Primary/first recurring failure:

```text
Error: Could not locate the bindings file.
...
node_modules\\better-sqlite3\\compiled\\26.13.1\\win32\\x64\\better_sqlite3.node
...
node_modules\\better-sqlite3\\lib\\binding\\node-v147-win32-x64\\better_sqlite3.node
```

This affects tests that create `better-sqlite3` in-memory databases, including project foundation-adjacent and legacy regression suites. Several PG foundation integration suites were skipped by their existing synthetic-isolated gate, including `repair.test.ts`, `inventory-repair.test.ts`, `inventory-repair03.test.ts`, `inventory-slice.test.ts`, and `inventory-upgrade.test.ts`.

The run also surfaced a small number of non-binding assertion failures, including `src/feishu/purchase-ledger-worker.test.ts` where an expected `state.write` call count was zero, and a `src/bitable/projections/projections.test.ts` `schema.fields` undefined error. These are not treated as pg-foundation conclusions because the run is broadly contaminated by the missing SQLite native binding.

No `spawn EPERM` occurred in this full-access test run; therefore no retry was made.

## Build command

Package-defined command:

```text
npm.cmd run build
```

Resolved scripts:

```text
npm run build -w @temu-analytics/shared && npm run build -w @temu-analytics/server && npm run build -w @temu-analytics/web
```

Exit code: **0**.

Completed phases:

- shared TypeScript build: passed
- server TypeScript build: passed
- web TypeScript build: passed
- Vite production build: passed
- Vite output: `dist/index.html`, CSS asset, JS asset; `5667 modules transformed`

Vite emitted warnings about a dynamically and statically imported client module and a large minified chunk. They did not fail the build.

## Scope conclusion

TypeScript and production compilation are green. Full Vitest is red primarily because the installed `better-sqlite3` package has no compatible native `.node` binding for Node `v26.13.1`; the existing PG integration suites remain gated/skipped without a synthetic PostgreSQL instance. The current run did not access production or start the ERP server.

Existing worktree modifications remain uncommitted and were not reset or overwritten.
