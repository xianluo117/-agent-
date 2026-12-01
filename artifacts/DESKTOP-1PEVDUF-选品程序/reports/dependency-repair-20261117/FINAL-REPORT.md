# Dependency repair report - 2026-11-17

## Result

The merged xuanping main revision is testable in the requested isolated worktree. Relevant and full isolated suites are green, with raw evidence preserved. No application-code change was needed.

- Source checkout: `D:\Code\xuanping`, branch `main`.
- Exact base and unchanged final HEAD: `6e6b05177d015e36fae94f190c48230ad7b04917`.
- New worktree: `D:\Code\xuanping-worktrees\dependency-repair-20261117`.
- New branch: `dependency-repair-20261117`.
- Task environment: new worktree `.venv`, CPython 3.12.0, 64-bit Windows; `include-system-site-packages = false`.
- Sole tracked modification: two lines appended to existing `requirements-read-web.txt`:

```diff
+pypinyin
+Pillow
```

No commit, merge, push, deployment, production access, live PostgreSQL operation, or external service access was performed. Package installation was offline. Both existing worktrees were used read-only; creation of the requested worktree/branch necessarily updated shared Git metadata.

## Why these two dependencies

`selection_pipeline/product_number.py:16` imports `pypinyin` for category initials. `selection_pipeline/image_executor.py:83`, `image_smoke.py:157`, and `test_image_executor.py:13` import `PIL.Image`, provided by Pillow. The executor explicitly identifies Pillow in its missing-dependency error. No other requirements file exists.

Historical raw full-suite evidence actually contains **9 missing-pypinyin errors and 2 missing-PIL errors**, for 495 tests/11 errors. Its v2 narrative understated the breakdown. Historical files were not edited; copies are under `historical-inputs/`. These are pre-existing declaration gaps, not proof that the merge introduced a code regression.

A fresh baseline install of the original requirements reproduced the boundary: 22 dependency-focused tests, 10 errors (9 pypinyin plus one image_executor import error), exit 1. The baseline cannot discover the 28 image_executor tests without Pillow. With both dependencies installed, full discovery expands from historical 495 to 522 tests (27 more after replacing the failed module placeholder with 28 tests).

Only the two distribution names were added. No version floor, upper bound, server package, test rewrite, skip, or unrelated dependency was invented. Tested versions are frozen separately; the requirements file is not a lockfile. See `dependency-evidence.md` and `requirements-diff.stdout.txt`.

## Offline setup and provenance

No package index, PostgreSQL instance, business API, production service, or other external service was contacted.

- Original declared dependencies and transitives were recovered from the pre-existing local pip HTTP cache. `offline_cache.py` reads legacy cache envelopes; `offline-cache-inventory.json` records source paths and wheel SHA256 values.
- pypinyin/Pillow were absent from that cache. They were recovered read-only from `D:\Code\xuanping-worktrees\selection-refactor-20261115\.venv\Lib\site-packages` into report-local reconstructed wheel artifacts.
- Reconstruction checked installed RECORD SHA256/size values for 85 pypinyin files and 119 Pillow files, excluded installed script wrappers/bytecode/installation-only metadata, preserved package data/licenses/entry points/native modules, and regenerated destination RECORD. It did not run the protected interpreter, import from its package path, or install into an existing environment.
- These are **local reconstructed artifacts**, not original upstream wheels. Mutable installed RECORD consistency is not upstream authenticity or supply-chain certification. Task scripts are narrowly scoped recovery tooling, not generic adversarial archive/installed-tree validators.
- The final evidence verification re-read all recovered protected package files and their RECORDs and confirmed their hashes unchanged.
- Both pip installs used `--isolated --disable-pip-version-check install --no-index --no-cache-dir --find-links reports/dependency-repair-20261117/wheelhouse -r ...`. Only the new task `.venv` was the target.
- `pip check` passed. `dependency-probe.stdout.txt` confirms imports resolve exclusively inside the task `.venv`; no protected environment or prior integration environment is on the import path.

Selected installed versions: pypinyin 0.55.0, Pillow 13.0.0, SQLAlchemy 2.0.57, psycopg/psycopg-binary 3.3.9, Alembic 1.20.1, FastAPI 0.163.1, Jinja2 3.1.6. Complete freeze: `pip-freeze.stdout.txt`.

Reconstructed wheel SHA256 values:

- pypinyin: `b36af9a175f527c3fe1c3d2491de9d71cd57a2c3c464aaafa9ba6f217767813f`
- Pillow: `9a5bda3cb8e73bf303be49613782425f40109cf190ed55c2a9fe90e94e0aea9f`

## Test results

All tests use the unchanged `tools/run_isolated_tests.py` and the new `.venv\Scripts\python.exe`.

| Run | Tests | Errors/failures | Skipped | Exit |
| --- | ---: | --- | ---: | ---: |
| Original requirements, dependency-focused baseline | 22 | 10 expected missing-import errors | 0 | 1 |
| Repaired relevant suite | 153 | 0 | 0 | 0 |
| Repaired full isolated suite | 522 | 0 | 0 | 0 |
| Additional raw synthetic loopback HTTP flow | 1 | 0 | 0 | 0 |
| Isolation negative checks | 6 | 0 | 0 | 0 |

Relevant suite includes all 15 prior relevant modules plus `test_product_number` and `test_image_executor`. Exact module arguments are in `tests-relevant.command.txt`. Full suite command:

```text
.venv\Scripts\python.exe tools/run_isolated_tests.py
```

HTTP evidence command:

```text
.venv\Scripts\python.exe tools/run_isolated_tests.py reports.dependency-repair-20261117.http_acceptance
```

Each run has `.command.txt`, raw `.stdout.txt`, raw `.stderr.txt`, `.exit-code.txt`, and `.timing.txt`; `test-summary.json` and `evidence-summary.stdout.txt` summarize and validate them. There are no hidden skips. Offline installation, import smoke, and `pip check` also exited 0.

Isolation runner sanitizes inherited application config, restricts Python networking to loopback, rejects external DNS/subprocesses/nonfixture environment files/non-temporary SQLite, and monkeypatches psycopg connection methods to deny PostgreSQL even on loopback. Six negative checks verified those denials before I/O. This is Python-level best-effort isolation, not an OS firewall or a native-code network sandbox. No live database/migration validation is claimed; migration-related tests only render offline/mock operations.

## Synthetic loopback HTTP evidence

The report-local acceptance test uses the existing `test_read_http.RealHTTPTests` fixture: `DemoRepository`, `create_app`, and `tools/read_web_demo.make_server`, with explicit synthetic principals. It exercises real HTTP sockets, not only an ASGI test client. No production authentication/configuration or database is used.

- Address: `127.0.0.1:57136`; process PID `20956` (short-lived test runner, not a persistent server).
- Homepage `/`, product list `/products`, detail `/products/1`, API list, and CSRF: HTTP 200.
- Export creation: HTTP 201; CSV download: HTTP 200.
- Unauthenticated access: 401; missing-CSRF export: 403; viewer export download: 403; outsider detail: 404.
- CSV formula-neutralization and hidden-row exclusion asserted.
- CSV body SHA256: `ae38b434f58964ba9b637827dd5f6f4cf56ed13636772ec25a11ff85d19bcf33`.
- Cleanup: listener closed, server thread stopped, zero lingering workers; enclosing test process exited 0.

Raw per-request request metadata, response headers/status/body, audit events, response hashes, and lifecycle records are under `http/`. Any CSRF/export tokens are ephemeral synthetic test values only. This verifies the synthetic bridge/application flow, not a standalone production server, real identity integration, or live database connectivity.

## Existing-checkout preservation

No reset, clean, delete, installation, source edit, commit, or HEAD change targeted either existing worktree. The protected `selection-refactor-20261115` worktree was read only for state and the two existing installed packages.

`checkouts-before/after` succeeded and compares identical HEAD, branch, status, worktree/index diff hashes and byte manifests:

- Source checkout: 266 tracked + nonignored untracked files hashed; state/bytes unchanged.
- Protected checkout: 106 tracked files hashed; tracked bytes and untracked status names unchanged.
- Protected recovered package bytes/RECORDs separately rechecked unchanged (85 + 119 files).
- Protected untracked backups, ignored files, and unrelated venv files were not exhaustively hashed. Snapshots were taken after setup began; initial HEAD/status and operational command evidence supplement them. This is not a claim of a pre-task forensic snapshot of every filesystem byte.

Task status is only `M requirements-read-web.txt` and `?? reports/`. `.venv`, `.test-tmp`, and bytecode are ignored and remain confined to the new worktree. No cleanup/delete command was used. `git diff --check` passed. Both new branch HEAD and main remain at the requested base.

## Independent review

Independent read-only reviewer: agent `f82dc112-bcb6-4709-9150-095f0dfae76e`. Final verdict: **APPROVED**, no must-fix findings. The reviewer checked raw tests, minimal diff, provenance, HTTP bodies/lifecycle, and byte-identical checkout snapshot pairs, and independently verified both reconstructed wheel hashes and the CSV hash. It approved the two bare additions and corrected the historical error breakdown, while noting generic recovery-tool hardening limitations. Full review is recorded in `independent-review.txt`; the reviewer performed read-only inspection/hashing only, without writes, tests, Python execution/imports, installs, Git operations, database or external access. The manifest is generated after recording its review; manifest verification is performed by the parent, not claimed as independent.

## Evidence map and replay

- `setup-and-operations.txt`: bootstrap commands, failures/recoveries, safety scope, evidence operations.
- `commands-executed.txt` and `*.command.txt`: exact captured commands; report-local scripts contain exact snapshot/capture/hash logic.
- `requirements-before.txt`, `requirements-before-sha256.txt`, `requirements-diff.stdout.txt`: original requirement bytes/hash and two-line patch.
- `pip-install-*.{stdout,stderr,exit-code}.txt`, `pip-check.*`, `pip-freeze.*`, `dependency-probe.*`, `pyvenv-config.txt`: environment evidence.
- `wheelhouse/`, `offline-cache-inventory.json`, `reconstructed-wheel-provenance.json`: offline artifacts and provenance.
- `tests-*.{stdout,stderr,exit-code,command,timing}.txt`, `test-summary.json`, `isolation-guards.*`, `http/`: test and HTTP evidence.
- `source-snapshot-*.json`, `protected-snapshot-*.json`, `checkouts-*.stdout.txt`: state and byte comparison.
- `evidence-sha256.txt`: final SHA256 manifest covering evidence files, local wheel artifacts, report, and `../../requirements-read-web.txt`; `evidence-sha256-manifest.sha256` hashes the manifest. Self-referential hash-command output/manifests and generated report bytecode are excluded explicitly in `verify_evidence.py`.

To replay in this new worktree only, use the already-created `.venv` interpreter and the exact recorded test commands; or create another new task venv and install repaired requirements using `--no-index --find-links` pointing to this retained wheelhouse. Do not install into either existing worktree. This evidence validates the recorded offline package set, not arbitrary future unbounded dependency versions or a fresh public-index resolve.

Task ends here: no commit, merge, push, deployment, external service validation, or additional source changes are authorized.
