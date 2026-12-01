# Catalog implementation — attempt 06

## Goal

Close the unusable standalone PG CLI configuration gap, explicitly initialize only a new task-owned isolated PostgreSQL database, execute real CLI/concurrency/rollback/isolation validation when the runtime permits, obtain independent final-source-hash-bound review, and preserve attempt05 evidence.

Registration: **B-PC / DESKTOP-1PEVDUF / project selection / requirement catalog-20261116 / task catalog-import-gap-20261117**.

## Completed + evidence

### Actual execution space

- CWD: `D:\Code\xuanping-worktrees\catalog-20261117`.
- Branch: `catalog/catalog-20261117`.
- Expected base, observed initial HEAD, and final reviewed HEAD: `4d1c6bcf6ffc1dd6b31b8ce30e4e634075c54aa4`.
- Session: `session-d5137861-f956-42be-bf66-78021102bc21`; host `DESKTOP-1PEVDUF`.
- Checkpoint clock recorded in `git-review.log`: `2026-11-17T12:40:09.2883873+08:00`. Requested deadline remains 15:00 Asia/Shanghai; this is not a declaration of full requirement completion.
- Existing attempt05 work and unrelated untracked planning files were preserved. All **22** prior report/evidence entries still match attempt05 SHA256 values; its manifest itself is untouched. See `attempt05-preservation.log`. Changed source is correctly attributed to attempt06 rather than claimed unchanged against the old manifest.
- Parent is the only writer. One independent child was read-only, not a second implementation writer. Both inspected the skill catalog; no browser/frontend task or unexpected file ACL denial matched a skill. PostgreSQL restricted-token bootstrap is not an ACL-path denial, so no ACL repair was attempted.
- Harness launcher command is not exposed by this runtime snapshot; not fabricated. Actual task commands are recorded below. No commit/push/merge/fetch/pull/deploy, SSH, ERP access, paid calls, secret-file reads or existing-service changes occurred. No main/source-image program edits.

### Runnable changes

| Path | Attempt06 change |
|---|---|
| `selection_pipeline/catalog_import.py` | Added `--config-env NAME` on PG commands and explicit `init-task-schema`; lazy optional imports; engine lifecycle; rejects configuration on dry-run; reviewed catalog-only ID bound/version bump. |
| `selection_pipeline/catalog_runtime.py` | New strict in-memory environment-name configuration provider; task URL/scope/actual cluster identity verification; explicit empty-task-only transactional schema initialization. |
| `selection_pipeline/catalog_pg.py` | Shared numeric identity bound for scoped observation queries. Existing transactional snapshot persistence retained. |
| `tools/catalog_pg_live.py` | New opt-in fresh-directory-only local PG CLI integration harness with original command logs and own-server shutdown in finally. |
| `test_catalog_import.py`, `test_catalog_pg.py` | Review regression tests for oversized identity isolation and query rejection. |
| `test_catalog_runtime.py` | Explicit configuration, scope/URL/libpq rejection, redaction/disposal, schema guard and PostgreSQL address SQL tests. |
| `test_catalog_pg_live_harness.py` | Offline tests for no-op default, refusing existing cluster, and truthful bootstrap-failure evidence. |

Legacy shared normalization extraction from attempt05 remains; this attempt did not replace PG with SQLite or invoke the legacy workflow importer.

### Security and execution boundaries

- Normal `python -B -m selection_pipeline.catalog_import ... --config-env NAME` now constructs its repository from an explicitly named environment variable. No programmatic injection is required for this path.
- Configuration values never go in argv or ordinary logs. No automatic `.env`/service/password-file discovery. Ambient `PG*` configuration and URL query options are rejected. Explicit nonempty password is in memory only; TLS certificate auto-discovery is disabled for the task's loopback-only cluster.
- Fixed task database/user/data-directory, literal loopback, nondefault port and configured allowed org/shop tuples are checked. Actual current database/user/address/port/data-directory/system identifier are verified before repository use; initializer verifies identity again inside its transaction.
- `init-task-schema` is explicit. Commit never creates schema. Initialization refuses existing non-system schemas and public relations/functions/types. This is task-only initialization, not a shared Alembic upgrade.
- Preview remains dependency-free/no-network and imports no PG runtime/driver or old Storage/config modules. Actual clean-process proof: `preview-isolation.log`; actual standalone final preview: `final-cli-preview.log`.
- Product observations remain **immutable accepted snapshot history**, not active product state, generation projection, Web integration, confirmation or workflow execution.
- Independent review identified oversize-ID index risk. Numeric product IDs are now bounded to **256 ASCII bytes** at the catalog boundary, with row rejection retaining raw evidence. General text-field limit remains 65,536 bytes. Normalizer version is `legacy-source-v2-id-bound`; old preview IDs must be regenerated. This is a resource/index safety bound, not an invented vendor-format rule.

### Real PostgreSQL attempt — blocked, not mocked as passed

Installed binary source: `D:\Program Files\PostgreSQL\18\bin`.

- Actual `initdb --version` / `pg_ctl --version`: **PostgreSQL 18.7**.
- Binary hashes for initdb/pg_ctl/postgres: `pg-binary-hashes.log`.
- Exact attempted command (no credentials):

```text
D:\Program Files\PostgreSQL\18\bin\initdb.exe -D D:\Code\xuanping-worktrees\catalog-20261117\.catalog-pg-attempt06 -U catalog_task_owner --auth=trust --encoding=UTF8 --locale=C
```

The newly created dedicated directory reached bootstrap, then native initdb exited **1**:

```text
could not create restricted token: error code 87
could not re-execute with restricted token: error code 3
Execution of PostgreSQL by a user with administrative permissions is not permitted.
child process exited with exit code 1
```

Original stdout/stderr are retained in `initdb.log`, including automatic removal of the failed new data directory. `pg-runtime-blocker.json` records the resulting state. A separate existence check confirmed the directory is absent.

| Resource/action | Actual outcome |
|---|---|
| Dedicated directory | `.catalog-pg-attempt06`; created by initdb, auto-removed after bootstrap failure; absent afterward |
| Port | None selected/reserved; initialization failed before startup |
| Server PID | None; no server started |
| `pg_ctl start` | Not attempted after failed initdb |
| `pg_ctl stop` | Not required: no owned server exists |
| Existing PG service/database | Not connected to, changed, stopped or borrowed |
| Real commit/query/concurrency/fault/isolation assertions | **0 executed; NOT PASSED** |
| Cleanup | Native initdb removed its own failed directory; no manual deletion or service cleanup |

No retry under the same unsupported token/runtime, no ACL escalation, no admin-account/service alteration, no trust weakening of any existing database, and no fallback to another project's PG or credentials.

The opt-in live harness is executable code, but its planned live matrix is still unexecuted here: separate-process preview/commit/readback; same-scope repeat; two concurrent commits; global zero-write hash mutation; partial raw rejection; org and shop isolation; and a database trigger fault on row251 to verify rollback after the first row chunk. Harness source also checks explicit schema reinitialization refusal. Its three safety tests are mocks, not real PG lifecycle proof. Shutdown failure cannot produce a success receipt. Trust authentication is only for the new synthetic loopback cluster, not a production authentication recommendation.

### Commands and actual test counts

PG-capable existing interpreter (no installs):
`D:\Code\xuanping-worktrees\dependency-repair-20261117\.venv\Scripts\python.exe`.

1. `-B -m unittest -v test_catalog_import test_catalog_pg test_catalog_runtime` — **29 passed**, `focused-tests.log`.
2. `-B -m unittest -v test_catalog_import test_catalog_pg test_catalog_runtime test_catalog_pg_live_harness` — **32 passed**, `final-focused-tests.log` (pre-review).
3. `-B -m unittest discover -v` — **554 passed in 106.989s**, `full-regression.log`; job `pwsh-6ba63dc037774a1d` collected, exit0.
4. After review fixes, same four-module focused command — **35 passed in 0.342s**, `review-fix-focused-tests.log`.
5. After review fixes, full discovery — **557 passed in 102.724s**, no skips; job `pwsh-28c7587f274b48ce` collected with exit0; `review-fix-full-regression.log`.
6. Minimal interpreter `D:\Code\xuanping\.venv\Scripts\python.exe -B -m selection_pipeline.catalog_import import --file reports/catalog-import-gap-20261117/attempt-05/synthetic.json --org synthetic-org --shop synthetic-shop --mode dry-run` — actual success; final output in `final-cli-preview.log`, synthetic 3 rows / 1 accepted / 2 rejected / 1 duplicate.
7. Real subprocess `batch ... --config-env CATALOG_TASK_NEGATIVE_TEST`, with a generated in-memory synthetic config targeting a disallowed address — exit2 before connection, with no credential or address disclosure. Original stdout/stderr and assertion result: `cli-config-refusal*.log`.
8. Minimal interpreter `-B tools/catalog_pg_live.py` — default no-op succeeded, `live-harness-default.log`. The opt-in harness was not rerun after the already-proven native bootstrap blocker.
9. `git diff --check` passed before full runs; final verification is recorded with evidence hashes.

PowerShell's native-stderr wrapper may label unittest output `NativeCommandError` despite a successful exit; summaries and process exit codes above are the acceptance evidence. All PG transaction tests in these unit suites are explicitly offline mocks/dialect checks, not live PG assertions.

### Independent review

Reviewer child: `41cf98d5-f212-4aea-9541-08c7d52726d1`, read-only.

Initial verified manifest SHA256: `f2072a3170f4f6bf47f4138475d10eec26bd3c286cab29441018d87866057431` (preserved as `SOURCE_SHA256.initial.txt`). Reviewer independently hashed all11 files and inspected actual source/evidence, not this report's claims. Findings:

- **Medium:** oversized numeric IDs could exceed PG B-tree tuple limits after accepted preview. Fixed with shared catalog ID bound, raw-preserving rejection, version bump and boundary/query tests.
- **Medium:** SQL `NOT LIKE 'pg_%'` treats underscore as wildcard and could hide a legal user schema `pgcustom`. Fixed with exact reserved-prefix detection and no-DDL regression.
- Parent additionally normalized the PostgreSQL address with `host(inet_server_addr())` rather than relying on inet text-mask representation; tested the exact guard SQL.

Final source manifest SHA256 submitted for independent rereview:
`1490f92bf2cb0c4416cf01c5cf952880918014ae0e3ebba45f2ec48f75579b19`.

Final rereview independently verified all 11 source hashes and accepted both fixes with **no unresolved critical/high/medium findings within the reviewed scope**; actual attestation is recorded in `REVIEW.md`. Review does not waive the real-PG blocker or establish production suitability. No source changes are permitted after that final hash binding without fresh validation/review.

## Overall

**Standalone explicit CLI configuration gap implemented and offline-validated. Real PostgreSQL acceptance remains blocked by the observed Windows bootstrap runtime.** Do not mark the full catalog requirement complete, do not count mocks as live tests, and do not claim active product projection/Web integration.

## Next

1. Provide a supported, authorized unprivileged execution runtime for the installed PG binaries without modifying existing services or borrowing credentials. The exact token/bootstrap error above is the prerequisite to resolve; do not repeat the same failing initdb command unchanged.
2. Run the opt-in task validator on a fresh dedicated directory, retain its original live logs, verify own-server shutdown, and obtain real commit/repeat/fresh-read/concurrency/rollback/isolation evidence. Review privilege boundaries separately from synthetic superuser/trust test conditions.
3. After the live snapshot slice is accepted, integrate the established product/source-snapshot/generation/outbox and Web read-projection contracts through the migration owner. Validate a genuine dianleida source sample before claiming raw vendor mapping.

## Evidence and A-side sync boundary

`SHA256SUMS.txt` is the local integrity manifest. `SYNC_WHITELIST.txt` lists **only explicitly allowed report/log/hash-metadata files with SHA256**, not a recursive directory sync. No source dumps, Python source/tests, dotenv/config values, passwords, credentials, database files or cluster data are in that A-side whitelist. Attempt05 files are preserved and are not copied into the attempt06 A bundle. A local runtime JSON is evidence, but may be excluded from the stricter report/log whitelist. No actual cross-machine sync was performed by this session.
