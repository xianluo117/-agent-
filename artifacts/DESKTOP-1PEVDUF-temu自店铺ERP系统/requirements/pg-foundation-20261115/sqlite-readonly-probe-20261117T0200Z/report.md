# SQLite read-only acceptance probe: local binding repair

- Worktree: `D:\Code\temuproductanlay-pg-foundation-20261115`
- Target: `D:\TemuData\manual-backup\temu-analytics.sqlite`
- Scope: authorized `node_modules`-only rebuild, then existing-runtime/binding inspection
- Production, credentials, source, ACL/profile/configuration, app startup, copy, migration, commit, push, merge, and deploy: none

## Pre-repair state

- `better-sqlite3` package: `12.11.1`
- `package-lock.json` SHA256: `333D9CC15728BD04CE710CF166F7764D5C0199033761415843803BC3F02706E3`
- `node_modules\\better-sqlite3` last write UTC: `2026-11-15T08:37:51.5808501Z`
- `node_modules\\better-sqlite3` native `.node` files: none
- `node_modules\\better-sqlite3\\package.json` SHA256 after: `4665126292EFF5DFFE6C0FFABF98C4DE18E479AA0B53EDD775028EB567B3ECC1`

Database before:

- Bytes: `2449166336`
- SHA256: `92CE132CCA713C83B6B60D1C2789E6FB888325EACF66B4DB6D034433F9B36E69`
- Last write UTC: `2026-11-16T14:58:34.5579539Z`

## Authorized rebuild

Exact command:

```powershell
npm.cmd rebuild better-sqlite3 --build-from-source
```

Exit code: **1**.

Exact failure:

```text
npm warn Unknown cli config "--build-from-source". This will stop working in the next major version of npm.
npm error code EPERM
npm error syscall spawn
npm error errno -4048
npm error Error: spawn EPERM
npm error at ChildProcess.spawn (node:internal/child_process:486:11)
npm error at spawn (node:child_process:860:9)
npm error at runScriptPkg (...@npmcli/run-script...)
npm error The operation was rejected by your operating system.
npm error Log files were not written due to an error writing to C:\Users\ED\AppData\Local\npm-cache\_logs
```

The operation stopped after this failure. No install, download, compiler installation, or second rebuild was attempted.

## Post-failure compatibility inspection

- `where.exe node` → `C:\Program Files\nodejs\node.exe`
- `node --version` → `v26.13.1`
- `where.exe node22` → no file found
- `where.exe node24` → no file found
- Native `.node` files under `node_modules\\better-sqlite3`: none
- Package version after: `12.11.1`
- `package-lock.json` SHA256 after: `333D9CC15728BD04CE710CF166F7764D5C0199033761415843803BC3F02706E3` (unchanged)
- Package directory last write after: `2026-11-15T08:37:51.5808501Z` (unchanged)

## SQLite query status

**No SQLite query ran.** The native binding was still unavailable after the rebuild failure, so the read-only open could not be attempted. Therefore these are all `BLOCKED`/not executed:

- `readonly:true,fileMustExist:true` open
- `query_only`
- `integrity_check`
- aggregate `foreign_key_check`
- public `sqlite_master` table/index names
- per-table `COUNT(*)`
- `schema_migrations` versions

No integrity result is claimed.

## Post-probe database preservation

- Bytes after: `2449166336`
- SHA256 after: `92CE132CCA713C83B6B60D1C2789E6FB888325EACF66B4DB6D034433F9B36E69`
- Last write UTC after: `2026-11-16T14:58:34.5579539Z`

Before and after byte count, SHA256, and last-write timestamp are identical. The database was not written or copied.
