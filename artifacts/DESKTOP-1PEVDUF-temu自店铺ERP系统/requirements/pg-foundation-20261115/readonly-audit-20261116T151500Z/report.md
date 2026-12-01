# Read-only backup audit

- Attempt: `readonly-audit-20261116T151500Z`
- Hostname: `DESKTOP-1PEVDUF`
- Identity: `desktop-1pevduf\\ed`
- CWD: `D:\Code\temuproductanlay-pg-foundation-20261115`
- Target: `D:\TemuData\manual-backup`
- AGENTS.md: none found under the workspace or `D:\Code`
- ACL/plugin/profile/system settings: not changed
- Production, C:, ERP, migrations, copy, commit, push, merge, deploy, and production switch: not performed

## Host/tools/worktree

Available commands discovered: `pwsh`, `git`, `icacls`, `Get-Acl`, and `py.exe`. `sqlite3.exe` and `python.exe` were not present. Worktree is `req/pg-foundation-20261115` at `dd1ca17`; pre-existing modified/untracked files were observed and left untouched.

## Minimal supported read-only access diagnosis

The prior error is caused by treating `D:\TemuData\manual-backup` as an additional **writable** directory via `--add-dir`. Windows ACL confinement does not support additional writable roots in this host configuration. The minimal supported read-only attempt is therefore: do not use `--add-dir`, and issue read-only file operations against the exact path. PowerShell file metadata, directory listing, `Get-Content`, and `Get-FileHash` succeeded without an ACL change.

There is no supported read-only `--add-dir` grant exposed here. A child `py.exe` process attempting the same external path was denied by confinement, so the SQLite portion cannot be completed in this session without violating the no-ACL/no-copy constraints. The ACL-diagnosis skill was loaded, but its repair command was intentionally not run because the request forbids ACL changes.

## Exact commands and statuses

1. `Get-Item D:\TemuData\manual-backup; Get-Acl D:\TemuData\manual-backup; Get-ChildItem ...` — **PASS**; directory exists, owner `DESKTOP-1PEVDUF\\ED`; only the two requested files were selected; no sidecars found.
2. `Get-FileHash -Algorithm SHA256` plus `Get-Item.Length` for `temu-analytics.sqlite` and `SHA256SUMS.txt` — **PASS**.
3. `Get-Content D:\TemuData\manual-backup\SHA256SUMS.txt` — **PASS**; declared hash matches the computed SQLite SHA256.
4. `py -3 -` with `sqlite3.connect('file:D:/TemuData/manual-backup/temu-analytics.sqlite?mode=ro', uri=True)` and `PRAGMA query_only=ON` — **BLOCKED** with `sqlite3.OperationalError: unable to open database file`. No database write or startup occurred.
5. Repeat `Get-FileHash` and byte counts after all attempts — **PASS**, identical to before.

## File evidence

| File | Bytes before/after | SHA256 before/after |
|---|---:|---|
| `temu-analytics.sqlite` | 2449166336 / 2449166336 | `92CE132CCA713C83B6B60D1C2789E6FB888325EACF66B4DB6D034433F9B36E69` / same |
| `SHA256SUMS.txt` | 88 / 88 | `02BEFDFD6B46E321D460B715921295D92EC09EFBB38D2AE5D39C062494033AFD` / same |

`SHA256SUMS.txt` contains:

```text
92ce132cca713c83b6b60d1c2789e6fb888325eacf66b4db6d034433f9b36e69  temu-analytics.sqlite
```

Sidecars checked: `-wal`, `-shm`, and `-journal` variants for both requested files. **None present.**

## SQLite result

Not available because the confined Python child could not open the exact external path. Consequently `integrity_check`, aggregate `foreign_key_check`, public table/index/schema_migrations names, and counts are **BLOCKED**, not falsely reported as passed. No immutable or create option was used; no application startup occurred.

## Artifacts

- `artifacts/readonly-audit-20261116T151500Z/manifest.json`
- `artifacts/readonly-audit-20261116T151500Z/report.md`
