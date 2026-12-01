# In-process Node SQLite read-only probe

- Attempt: `sqlite-readonly-probe-20261117T0030Z`
- Worktree: `D:\Code\temuproductanlay-pg-foundation-20261115`
- Target: `D:\TemuData\manual-backup\temu-analytics.sqlite`
- Mode: offline, read-only probe only
- Production, credentials, C: data, ACL/profile/plugin, package installation, app startup, copy, migration, and source modification: none

## Package metadata inspected first

`apps/server/package.json` declares `better-sqlite3` (`^12.2.0`) and `@types/better-sqlite3`. `package-lock.json` resolves `better-sqlite3` to `12.11.1`. No `sqlite3` or `@libsql` runtime dependency was found. The already-installed `node_modules\better-sqlite3` package directory and package metadata were present.

## Exact commands and results

1. `Get-Item -LiteralPath D:\TemuData\manual-backup\temu-analytics.sqlite` plus `Get-FileHash -Algorithm SHA256` — **exit 0**.
2. Inline Node stdin probe using the installed `better-sqlite3` module — **exit 1**.
3. Repeat `Get-Item` plus `Get-FileHash -Algorithm SHA256` — **exit 0**.

Probe code used an in-process binding only:

```js
import Database from './node_modules/better-sqlite3/lib/index.js';
const db = new Database('D:/TemuData/manual-backup/temu-analytics.sqlite', {
  readonly: true,
  fileMustExist: true
});
db.pragma('query_only = ON');
db.pragma('integrity_check');
SELECT count(*) FROM pragma_foreign_key_check;
-- public sqlite_master table/index names and table counts
```

No `immutable`, create, write, migration, copy, or application startup mode was used.

## Exact binding error

The installed JavaScript package exists, but its native binding is absent for the active runtime (`Node.js v26.13.1`):

```text
Error: Could not locate the bindings file.
Tried:
... node_modules\\better-sqlite3\\build\\better_sqlite3.node
... node_modules\\better-sqlite3\\build\\Release\\better_sqlite3.node
... node_modules\\better-sqlite3\\compiled\\26.13.1\\win32\\x64\\better_sqlite3.node
... node_modules\\better-sqlite3\\lib\\binding\\node-v147-win32-x64\\better_sqlite3.node
```

The constructor failed while loading the native binding, before opening the SQLite file. Therefore **no database query succeeded**: `query_only`, `integrity_check`, `foreign_key_check`, public schema enumeration, and table counts are all `BLOCKED`/not executed.

This is a different blocker from the prior Python attempt: the package is declared/installed, but no compatible native binding is available. The prior Python confinement error remains retained as prior evidence; it was not retried or altered.

## File preservation evidence

| Measurement | Before | After | Result |
|---|---:|---:|---|
| Bytes | `2449166336` | `2449166336` | unchanged |
| SHA256 | `92CE132CCA713C83B6B60D1C2789E6FB888325EACF66B4DB6D034433F9B36E69` | `92CE132CCA713C83B6B60D1C2789E6FB888325EACF66B4DB6D034433F9B36E69` | unchanged |
| Last write UTC | `2026-11-16T14:58:34.5579539Z` | `2026-11-16T14:58:34.5579539Z` | unchanged |

No database content or metadata was modified by this probe.
