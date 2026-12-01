# Legacy local integration recovery report v2 — 2026-11-17

## Outcome

The merged `main` checkout is now testable using a task-local environment, and the synthetic loopback application was verified end to end without live PostgreSQL or production access.

- Workspace: `D:\Code\xuanping`
- Branch: `main`
- HEAD: `6e6b05177d015e36fae94f190c48230ad7b04917`
- Prior target: `d1ba56de982677c89e6f663ddb73643f85cfa91b`
- No new code fix was made and no commit was created.
- No push, deploy, live PostgreSQL access, business-database migration, or production write occurred.
- Source worktree was not modified.

## Environment and dependencies

The source worktree had a `.venv`, but a separate task-local environment was used to avoid modifying or relying on the source worktree environment:

`C:\Users\ED\AppData\Local\Temp\xuanping-integration-20261117`

Only `requirements-read-web.txt` was installed. Installation exited `0`. The package source was PyPI / `files.pythonhosted.org`, as recorded in `dependency-setup/pip-install.stdout.txt`. Installed declared package versions and locations are recorded in `recovery-v2-meta/pip-show.stdout.txt`; the freeze is in `dependency-setup/pip-freeze.txt`.

Key versions:

- SQLAlchemy 2.0.57
- psycopg 3.3.9 and psycopg-binary 3.3.9
- Alembic 1.20.1
- FastAPI 0.163.1
- Jinja2 3.1.6

The initial Python version probe script had a quoting/type error; that failed evidence is preserved. The authoritative package metadata probe is `recovery-v2-meta/pip-show.*` with exit code `0`.

`pypinyin` was not installed because it is not declared by the project dependency files inspected. The fresh test errors show that the existing `selection_pipeline/product_number.py` dynamically imports it. A parent-to-source diff confirms that `selection_pipeline/product_number.py` was not changed by the merged commit (`recovery-v2-meta/product-number-merge-diff.exit-code.txt` is `0`). Therefore this is classified as a dependency/setup gap, not a proven defect introduced by this merge. No requirements file was broadened.

## Fresh isolated tests

All fresh test evidence is under `recovery-v2-tests/`.

### Relevant merged-feature suite

Command:

```text
C:\Users\ED\AppData\Local\Temp\xuanping-integration-20261117\Scripts\python.exe tools/run_isolated_tests.py test_frontend_redesign test_migration_audit test_number_snapshot test_password_file_preflight test_pg_backup_receipt test_pg_delivery_receipt test_pg_live_gate test_pg_product_number test_pg_read test_read_bridge test_read_form test_read_http test_task_pg_cluster test_task_tmp_acl_plan test_web_read
```

Result:

- 122 tests run
- 6 errors
- 0 skipped
- exit code `1`
- All six errors are `ModuleNotFoundError: No module named 'pypinyin'` in product-number tests.

Evidence: `recovery-v2-tests/relevant.stdout.txt`, `relevant.stderr.txt`, `relevant.command.txt`, `relevant.exit-code.txt`, `relevant.counts.txt`.

### Full isolated suite

Command:

```text
C:\Users\ED\AppData\Local\Temp\xuanping-integration-20261117\Scripts\python.exe tools/run_isolated_tests.py
```

Result:

- 495 tests run
- 11 errors
- exit code `1`
- Remaining errors are the six `pypinyin` failures plus a pre-existing PIL/image-related test failure.

Evidence: `recovery-v2-tests/full.stdout.txt`, `full.stderr.txt`, `full.command.txt`, `full.exit-code.txt`, `full.counts.txt`.

No test failure was treated as a reason to modify merged code because the failures were not proven to originate in the merged diff.

## Synthetic loopback HTTP verification

The existing `tools/read_web_demo.py` entry was started with the task-local interpreter on loopback only. It uses synthetic in-memory fixtures and does not connect to PostgreSQL.

Successful evidence is under `recovery-v2-http-attempt-06/`:

- PID: `13504`
- Port: `18771`
- Bind: `127.0.0.1`
- Lifecycle: `cleaned=true`
- CSRF endpoint: HTTP `200`
- Homepage `/`: HTTP `200`, `text/html; charset=utf-8`
- List `/products`: HTTP `200`, `text/html; charset=utf-8`
- Detail `/products/1`: HTTP `200`, `text/html; charset=utf-8`
- CSV creation `POST /api/v1/exports`: HTTP `201`
- CSV download: HTTP `200`, `text/csv; charset=utf-8`
- CSV SHA-256: `AE38B434F58964BA9B637827DD5F6F4CF56ED13636772EC25A11FF85D19BCF33`

The exact response bodies, headers, statuses, PID, port, and cleanup record are preserved in that directory. Earlier diagnostic HTTP attempts are also preserved and show the cookie/request-format troubleshooting; they do not replace the successful attempt-06 evidence.

## Fixes and changed paths

No source fix was applied. No commit was created. No tracked files were changed during recovery. New evidence files were created only under `reports/legacy-local-integration-20261117/`.

## Independent review

The independent read-only v2 review is in `independent-review-v2.txt`.

Conclusion:

- No other small, clearly proven merged-scope defect was found.
- The `pypinyin` omission is a low/medium dependency/setup gap, not a proven merged-code regression because `product_number.py` was not part of the merge diff.
- Prior low-priority concerns remain: PG pool argument type checks in `selection_pipeline/pg_read.py`, unbounded Text inputs in PG write APIs, and destructive/unconditional migration operations.
- The source worktree remains unchanged at `6e6b05177d015e36fae94f190c48230ad7b04917` with only its pre-existing untracked `.taste-skill/`, `backup/`, and `reports/` paths.

## Feishu record boundary

No dedicated Feishu integration-record file or authorized Feishu update mechanism was present in the target checkout. The existing Feishu-related plan files are pre-existing untracked files and were not overwritten or modified. No external Feishu access was attempted. The completed evidence is therefore recorded locally in this report and its evidence directory only.

## Unverified boundaries

- Tests are not fully green because the declared dependency set does not include `pypinyin`, and one full-suite image test still fails due a PIL-related dependency boundary.
- No live PostgreSQL connection, business migration, write-path execution, or production data validation.
- The HTTP verification is synthetic/in-memory only; it does not establish real authentication, database connectivity, or production deployment readiness.
- No push, deployment, external Feishu update, or commit.
