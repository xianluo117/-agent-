# Catalog implementation — attempt 05

- Task: `catalog-import-gap-20261117`; requirement: `catalog-20261116`.
- Requested deadline: 2026-11-17 15:00 Asia/Shanghai. No unsupported assertion about meeting wall-clock deadline is made.

## Goal

Canonical JSON/CSV → offline deterministic preview → explicitly authorized PostgreSQL commit → scoped batch/product query. This delivery implements executable preview plus a PG **batch/row observation snapshot** slice. It does **not** declare the complete catalog requirement accepted.

## Completed

### Actual checkout and ownership

- Host: `DESKTOP-1PEVDUF`.
- Session: `session-d5137861-f956-42be-bf66-78021102bc21`.
- CWD: `D:\Code\xuanping-worktrees\catalog-20261117`.
- Branch: `catalog/catalog-20261117`.
- Expected base, observed starting HEAD and reviewed HEAD: `4d1c6bcf6ffc1dd6b31b8ce30e4e634075c54aa4`.
- Starting status had untracked `plan/B-PC-catalog-20261117-S0-fidelity-manifest.md`, `plan/B-PC-catalog-20261117-baseline-execution-plan.md` and `reports/`; these were preserved. No catalog source existed at startup.
- Human assigned this session as the sole catalog writer. No child agents or other catalog writers were started. A Win32 process-name query returned no usable ownership evidence; this is not a proof that all other host agents are absent. Only this task's test jobs were managed.
- Skill catalog inspected: browser/frontend skills do not match; no unexpected ACL denial occurred, so no diagnostic skill applied.
- Harness startup command is **not exposed** by the runtime snapshot; not fabricated. The first successful task shell was run with the explicit CWD above. Observed Python startup argv and interpreter identity are in `runtime.json`; executable commands below are the actual task entry commands.

### Changed source paths

| Path | Change |
|---|---|
| `selection_pipeline/source_normalization.py` | Extracted pure `business_url`, `import_records`, `normalize_source` from existing logic. |
| `selection_pipeline/cli.py` | Imports the shared legacy functions; old flow-import behavior retained. |
| `selection_pipeline/storage.py` | `_source = staticmethod(normalize_source)`; no Storage creation in catalog preview. |
| `selection_pipeline/catalog_import.py` | Standalone bounded JSON/CSV parser, deterministic preview and explicit injected CLI commands. |
| `selection_pipeline/catalog_pg.py` | PG-only explicit transactional batch/raw-row snapshot store; scoped batch and product-observation queries; review-only DDL. |
| `test_catalog_import.py` | 11 offline preview/CLI tests. |
| `test_catalog_pg.py` | 9 mocked PG transaction/dialect contract tests, explicitly skipped without SQLAlchemy. |

Reports, synthetic input/output, candidate DDL and logs are confined to the task report directories. Existing planning files and unrelated image/frontend source were not edited. No Git commit/fetch/pull/push/merge, deployment, production migration, secret-file read, ERP access or paid external call was performed. Existing sibling Python executables were used, not copied or modified as source.

### Implemented behavior

- Required org/shop; fixed versioned canonical legacy mapping with raw dianleida explicitly **unverified**.
- Raw-byte SHA256, versions, logical row range, accepted/rejected/duplicate counts, stable preview ID; no clock/path/randomness dependency.
- Unknown fields and rejected raw values retained. Invalid rows isolated; syntax/encoding/duplicate-key/header/nonfinite/bounds failures reject the file.
- Limits: 4 MiB file, 10,000 rows, 65,536 UTF-8 bytes per text key/value, depth 32. Unsupported XLS/XLSX refused.
- Preview uses only standard library and the extracted pure module. No env load, rule fetch, Storage construction, database import or network action. Clean-process module isolation passed.
- AST comparison confirms all three extracted function bodies are identical to reviewed HEAD, including Chinese source-field names. See `normalization-parity.log`.
- PG commit explicitly requires preview ID, expected file hash, actor and injected scoped repository. Re-read/reparse precedes connection. A single transaction stores original bytes plus batch and row evidence; scoped PK/ON CONFLICT implements batch retry reuse. No SQLite replacement.
- Query returns scoped batch summaries and bounded immutable product observations. It does not choose an active/latest product or invent freshness/confirmation/SKU/generation semantics.
- PG CLI without an injected repository refuses. No credential lookup, argv password/DSN, implicit DDL or implicit workflow execution.

### Commands and results

Commands executed from the CWD above, with output captured in the named logs:

1. `D:\Code\xuanping\.venv\Scripts\python.exe -B -m unittest -v test_catalog_import` — **9 passed**, `preview-tests.log` (initial slice).
2. Same interpreter with `-B -m unittest -v test_catalog_import test_catalog_pg test_reassess test_recovery test_text_business_rules` — **53 tests, 1 import error** because that environment lacks SQLAlchemy; retained in `affected-tests.log`. Not claimed as passing.
3. `D:\Code\xuanping-worktrees\dependency-repair-20261117\.venv\Scripts\python.exe -B -m unittest -v test_catalog_import test_catalog_pg test_reassess test_recovery test_text_business_rules` — **61 passed**, `affected-tests-pg-env.log`.
4. PG-capable interpreter with `-B -m unittest discover -v` — **540 passed in 103.041s**, `full-regression.log`, background job `pwsh-dfad0d2e1fdc4475`, collected exit 0.
5. After final guards/tests, PG-capable interpreter with `-B -m unittest -v test_catalog_import test_catalog_pg` — **20 passed**, `final-focused-tests.log`.
6. Minimal main interpreter, same focused command — **11 passed, 9 explicitly skipped**, `minimal-env-tests.log`; dependency-free preview still executable.
7. Final PG-capable `-B -m unittest discover -v` — **542 passed in 103.612s**, no skips; job `pwsh-792ec987436040c3` collected with exit 0; `final-full-regression.log`.
8. `git diff --check` passed before final full regression. No commit was made.
9. Actual `-B -m selection_pipeline.catalog_import import --file reports/catalog-import-gap-20261117/attempt-05/synthetic.json --org synthetic-org --shop synthetic-shop --mode dry-run` succeeded; `cli-preview.json`. Synthetic example: 3 input, 1 accepted, 2 rejected, 1 duplicate. Two direct previews were exactly equal.
10. Clean-process stdin script checked absence of legacy CLI/storage/config/Feishu/SQLite/SQLAlchemy imports: **PASS**, `isolation.log`.

PowerShell wraps native stderr from unittest in `NativeCommandError` formatting even when tests succeed; acceptance above uses unittest summaries and process exit codes, not that wrapper label.

### Operational issues retained honestly

- First attempt-04 shell dispatch failed with ENOENT before running. A corrected explicit-CWD invocation succeeded and wrote the probe.
- A PowerShell default-encoding extraction temporarily corrupted Chinese text; it was detected immediately by file inspection and replaced using byte-preserving Git baseline reads. AST parity and regression validate the repaired result.
- One ad-hoc `python -c` isolation probe had broken PowerShell quoting and failed with malformed input. Replaced by a literal stdin script; passing isolation evidence is retained. This was not an importer regression.
- Earlier tool calls included same-mode permission metadata contrary to the user's omission request; no wider-access grant or approval was obtained. This procedural defect is not hidden as successful compliance.

## Overall

**Runnable offline preview complete for canonical legacy JSON/CSV; full end-to-end catalog acceptance pending.** PG implementation exists and is tested only with mocks/dialect compilation. `candidate-schema.sql` is NOT APPLIED and NOT wired into Alembic. No real PostgreSQL connection, migration, commit, readback, cross-process contention, rollback or privilege assertion occurred. The mocks do not establish live atomicity/concurrency/permissions.

Duplicate deterministic previews prove repeatability only. The PG code's unique-key retry contract is separate, and still needs live verification. The snapshot batch ID does not claim product-content deduplication or generation idempotency.

## Next concrete increment

1. Migration owner reviews and integrates the minimal `selection_catalog` candidate schema into the shared migration chain; review role grants, immutability and exact authorization boundaries. Do not auto-upgrade another agent's schema.
2. Obtain an explicitly authorized task-owned isolated PG instance and injected credentials. Run synthetic commit twice and read from a fresh connection; assert one batch, unchanged raw bytes/rows, and exact counts. Test concurrent same-file writers, cross-org/shop same ID, bad hash/preview rejection, fault-injected rollback, and least-privilege reader/writer behavior. Record real evidence separately from mocks.
3. Complete established catalog product/source-snapshot/generation/outbox contracts and connect to the existing five-table read projection. Current product query is observation history, not Web product-list parity. No late-source or A→B→A behavior is invented in this slice.
4. Validate a genuine dianleida sample and mapping before claiming vendor-format support. Preserve the synthetic marker until then.

See `USAGE.md` for executable preview and explicit repository-injection examples. `SHA256SUMS.txt` covers final changed source plus task evidence (excluding itself).
