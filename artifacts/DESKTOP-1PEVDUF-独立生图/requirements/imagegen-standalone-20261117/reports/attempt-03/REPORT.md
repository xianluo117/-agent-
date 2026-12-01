# Implementation report — imagegen-standalone-20261117 / attempt-03

## Goal / Completed / Overall / Next

- **Goal:** independent small Python CLI worker with runnable deterministic offline generation → R1 fake storage → fake imagehost → verified immutable result package, before 2026-11-17 15:00 Asia/Shanghai.
- **Completed:** working code, private Python environment/state, versioned schemas, two-color/six-job fixture, strict inputs and dependency validation, tenant/request digest idempotency/conflicts, frozen execution inputs, durable unknown intents, cancellation, read-only reconciliation, atomic export, independent consumer, unit tests and retained CLI evidence.
- **Overall:** offline vertical slice accepted: **21 tests run, 20 passed, 1 skipped; 15 retained commands, zero unexpected exits; six generated/stored/published jobs, 6/6/6 dispatch intents**. Not production-ready or a real-service acceptance. R1 remains unconfirmed. Real generation/storage/imagehost are disabled.
- **Next:** confirm R1 provider/protocol, approved test scope and credentials channel; confirm imagehost identity/query guarantees and model profile/budget/quality; agree canonical profile and consumer interoperability with catalog owner. Obtain explicit permission before any real model call/upload. No further abstraction is needed for this delivered offline slice.

## Actual environment / ownership

- Host: `DESKTOP-1PEVDUF` (B-PC).
- Main session: `session-1bd84745-5727-4136-9ade-90f2d20235ed`.
- Cwd and sole code/state write root: `D:\Code\imagegen-standalone`.
- Initial inspection: workspace empty; NTFS owner `BUILTIN\Administrators`. Matching process command lines showed only inspection shell. This is a point-in-time check, not proof of absence of every possible writer.
- Contract/fixture child agent: `4d82f434-3c04-48ef-920d-e25d4b008ef9`; limited to contracts, fixture and contract tests. Finished before final report.
- Base executable: `C:\Users\ED\AppData\Local\Programs\Python\Python312\python.exe`; created new `.venv` via `py -3.12 -m venv .venv`. Actual runtime `3.12.0`, private executable `D:\Code\imagegen-standalone\.venv\Scripts\python.exe`.
- No third-party package dependencies; no pip/network resolution. `requirements.lock` records Python and zero packages.
- Only handoff read outside root: `D:\Code\xuanping\reports\imagegen-standalone-20261117\attempt-02\REPORT.md`. No broad discovery, reference imports, config/database access, worktree writes, Git changes, SSH, deployments or production mutations.
- Available skill catalog was reviewed. Browser, frontend design and ACL-denial repair do not match this task; no skill loaded and no denial requiring ACL work.

## Delivered files

All workspace files are new; no prior files were overwritten. Primary deliverables:

| Area | Files |
|---|---|
| CLI/state | `imagegen_service/__init__.py`, `__main__.py`, `service.py` |
| Adapter boundaries | `imagegen_service/adapters.py` |
| Contracts/consumer | `imagegen_service/contracts.py`, `consumer.py`, `contracts/input.schema.json`, `result.schema.json`, `cancel.schema.json` |
| Reproducible fixture | `make_fixture.py`, `fixtures/two-colors/input.json`, two PNG assets |
| Regression tests | `tests/test_contracts.py`, `tests/test_service.py` |
| Evidence runner | `run_acceptance.py`, `evidence/commands.json`, `01.log`–`15.log`, `summary.json` |
| Sample output | `evidence/sample-export/` with READY, result/input manifests, source assets, six execution manifests and six deterministic output PNGs |
| Private durable demo state | `evidence/sample-state/`, `evidence/unknown-state/`: SQLite, frozen inputs/executions, receipts, object store and assets |
| Operations/report | `README.md`, `requirements.lock`, `STATUS.md`, this report, `write_checksums.py`, `SHA256SUMS` |

`SHA256SUMS` records exact relative paths and SHA256 of all delivered source, contracts, fixtures, test code, logs, report and quiescent demo state. It excludes generated `.venv`, `__pycache__`, `.pyc` and itself. Environment is reproducible from base Python; it is not a vendored executable bundle.

## Behavior verified

1. `submit`: strict versioned input, unknown/extra field and duplicate-key rejection, no float/nonfinite/unsafe integer acceptance, input digest and PNG integrity checks. Snapshot/request/tenant/strategy/destination data frozen. Duplicate tenant/request same digest returns same opaque task; changed digest conflicts.
2. `worker-once`: standalone SQLite and global create-exclusive worker lock. Exactly three jobs per stable color; `text-only-layout-v2` ordered roles. Parent must be same-color/same-generation slot1. Immutable execution manifest stores actual parent content SHA256, full final prompt and model params before generation intent.
3. Generation/storage/imagehost stages persist unknown before side effect. Failures stop; no automatic repeated POST, model switch, retry attempt or regeneration after publication failure. Counts measure dispatch intents, not remote billing.
4. `cancel`: atomically blocks future claims, allows already-started effect to return without starting later side effects, prevents export; cancelled unknown late receipts stay quarantined. No claim of remote cancellation/refund.
5. `reconcile`: reads local fake receipts only; verifies bytes; absent receipt leaves unknown and never authorizes a new call.
6. `export`: success-only, verified bytes/execution hashes, immutable destination, complete package prepared in unique temporary directory then renamed with READY digest. Consumer checks frozen source input, result schema, identity/snapshot/generation/strategy/target bindings, exact job set, parent SHA and phase assets.
7. Model, storage and imagehost fake adapters tested independently through phase receipt-loss tests. Storage physically writes a separate local object copy; imagehost identity-transforms bytes with separate descriptor/receipt and `fake-local://` URL.

### Retained exact commands / exit / count evidence

Every acceptance command's full argv, cwd, expected/actual exit and output log is in `evidence/commands.json` and numbered logs. `run_acceptance.py` itself completed exit 0. Table abbreviates commands only for readability:

| Log | Operation | Actual exit |
|---|---|---:|
| 01 | `-m unittest discover -s tests -v` — 21 run, 20 pass, one skip | 0 |
| 02 | `validate-input fixtures/two-colors` | 0 |
| 03–05 | submit → worker-once → status | 0 each |
| 06–07 | duplicate submit → repeated worker, still 6/6/6 intents | 0 each |
| 08–09 | export → verify-export, six valid jobs | 0 each |
| 10 | worker `--mode real`; explicit `R1_PROTOCOL_UNCONFIRMED` | **2 expected** |
| 11–13 | independent state submit → injected storage receipt loss → worker again, no repeat intent | 0 each |
| 14–15 | read-only reconcile → worker completes, exactly 6/6/6 intents | 0 each |

Task ID: `6ca3db14cd82dfff5694400e0e5ad6f573888f031b3f000893c121eb9f6a4b65`.

Unit suite covers canonical byte vectors, unknown versions/extra fields, duplicate keys, cross-color/generation/role/order mistakes, missing slots, invalid PNG/bytes/hash/dimensions, path traversal/ADS, insufficient or malformed inputs, digest conflict, duplicate submission, every phase's lost receipt, pre-call intent ambiguity, restart persistence, before-claim/during-call cancellation, late receipt quarantine, corrupted result bytes, second writer rejection and real-mode fail-closed. Symlink creation test skipped because Windows privilege was unavailable; rejection code exists but this OS-level case is **not claimed tested**.

Syntax was checked immediately after source writes/edits using the private Python `py_compile` (child initially used base launcher). Preliminary full test runs also passed. Initial `python` command was not on PATH; investigated with `py -0p` and corrected to the installed base launcher/private executable. The actual initial diagnostic failure was before application execution, not an application test failure.

## Startup

See `README.md` for full commands. From repository root:

```powershell
$python = '.\.venv\Scripts\python.exe'
& $python -X utf8 -m unittest discover -s tests -v
$task = & $python -X utf8 -m imagegen_service --state .local-state submit fixtures\two-colors | ConvertFrom-Json
& $python -X utf8 -m imagegen_service --state .local-state worker-once --task-id $task.task_id
& $python -X utf8 -m imagegen_service --state .local-state status $task.task_id
& $python -X utf8 -m imagegen_service --state .local-state export $task.task_id .local-export
& $python -X utf8 -m imagegen_service verify-export .local-export
```

Use a new export destination; existing exports are intentionally never overwritten. `run_acceptance.py` refuses to overwrite its existing evidence directory.

## Tested / untested adapters and honest limitations

| Adapter | Status |
|---|---|
| FakeGeneration | tested deterministic offline generation, frozen parent inputs, intent/receipt ambiguity |
| FakeStorage | tested local R1 logical simulation, checksum/object receipt and ambiguity reconciliation |
| FakeImageHost | tested local fake publish/receipt/asset and ambiguity reconciliation |
| Real R1 | not implemented; protocol unconfirmed; clear fail-closed guard tested |
| Real model / real imagehost / optional S3 | not implemented or tested; no real call/upload; reference R2 does not establish R1 |

- Canonicalizer implements a deliberately restricted JCS-compatible value domain with tested byte vectors (ASCII keys, safe integers, Unicode scalar strings), **not full RFC8785/JCS**. Floats and non-ASCII keys fail rather than silently mis-hash. This interoperability limitation is explicit.
- PNG-only bounded 8-bit RGB/RGBA noninterlaced subset, true decompression/filter decoding; no JPEG/WebP/animation or ancillary chunks. Fake images are tiny synthetic fixtures, not visual/business quality acceptance.
- Receipt schema objects permit provider-specific fields; strictness is strongest on input/result envelope/job shapes. Cancel JSON contract has a validator, while CLI cancellation is local task-ID based.
- Files are application-level create-once/checksummed, not OS immutable. Local state assumes trusted user/ACL and no adversarial filesystem swaps. No tenant authorization, source signature, HTTP/TLS, network policy enforcement or visual approval. No network client exists.
- Hard process kill/power loss and true multi-process cancellation races were not executed. Tests simulate persisted intent/receipt boundaries, service reopen and synchronous cancellation during adapter invocation. A hard kill leaves worker.lock; verify no writer before manual removal. Partial immutable writes fail closed, not auto-repaired.
- Original immutable request includes generation identity, preventing cross-generation references within the package; comparison to an external catalog's current generation/auth policy is outside this standalone consumer and remains the receiving owner's gate.

## Process deviations

Despite instruction to omit optional escalation metadata, write/edit/pwsh tool calls repeatedly carried `sandbox_permissions=workspace-write` and justification; tool schema exposed these fields as required. This was not fully compliant with the requested call format. No call used danger-full-access, no policy denial occurred, no rejection was retried by another channel, and no approved broader access was obtained. Only managed `DSH_SESSION_ID` runtime metadata was read; no secrets, `.env`, ERP or application configuration environment values were inspected. All content writes stayed within this workspace.
