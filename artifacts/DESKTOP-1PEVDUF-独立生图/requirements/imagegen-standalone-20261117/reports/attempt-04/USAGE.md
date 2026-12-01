# Independent Imagegen — attempt-04 usage

Host `DESKTOP-1PEVDUF` / B-PC; working directory `D:\Code\imagegen-standalone`.
This is an offline CLI vertical slice, **not completion of the entire project**.

## Runtime and fresh six-slot run

Use the existing private `.venv\Scripts\python.exe` (CPython 3.12.0). No shared selection venv or third-party dependencies. If installing on a new authorized workspace, `py -3.12 -m venv .venv` creates an isolated environment without downloading packages. No secrets/environment configuration is loaded.

Run from repository root in PowerShell. These are the README CLI operations with dedicated new directories; do not reuse preserved report state for new work:

```powershell
$p = '.\.venv\Scripts\python.exe'
& $p -X utf8 -m unittest discover -s tests -v
& $p -X utf8 -m imagegen_service validate-input fixtures\two-colors
$t = & $p -X utf8 -m imagegen_service --state .manual04-state submit fixtures\two-colors | ConvertFrom-Json
& $p -X utf8 -m imagegen_service --state .manual04-state worker-once --task-id $t.task_id
& $p -X utf8 -m imagegen_service --state .manual04-state status $t.task_id
& $p -X utf8 -m imagegen_service --state .manual04-state export $t.task_id .manual04-export
& $p -X utf8 -m imagegen_service verify-export .manual04-export
# Same request, same digest: returns original task; worker does not repeat effects.
& $p -X utf8 -m imagegen_service --state .manual04-state submit fixtures\two-colors
& $p -X utf8 -m imagegen_service --state .manual04-state worker-once --task-id $t.task_id
```

Expected: six jobs, stage intent totals generation/storage/image_host = 6/6/6; verified export. `calls` counts durable dispatch intents, not remote billing. Existing export destinations and fixture directories are never overwritten. Changed request content must have a recomputed digest; reusing tenant/request with changed digest fails conflict validation.

## Ambiguous receipt: read-only recovery, no repeated submit

```powershell
$u = & $p -X utf8 -m imagegen_service --state .manual04-unknown-state submit fixtures\two-colors | ConvertFrom-Json
& $p -X utf8 -m imagegen_service --state .manual04-unknown-state worker-once --task-id $u.task_id --fault storage
# Returns unknown and does not issue a duplicate effect:
& $p -X utf8 -m imagegen_service --state .manual04-unknown-state worker-once --task-id $u.task_id
& $p -X utf8 -m imagegen_service --state .manual04-unknown-state reconcile $u.task_id
& $p -X utf8 -m imagegen_service --state .manual04-unknown-state worker-once --task-id $u.task_id
& $p -X utf8 -m imagegen_service --state .manual04-unknown-state export $u.task_id .manual04-recovered-export
& $p -X utf8 -m imagegen_service verify-export .manual04-recovered-export
```

Fault names `generation`, `storage`, `image_host` simulate an effect whose receipt was lost. Prefix `before-` simulates interrupted intent before the effect; if no receipt exists, reconcile leaves unknown. Never infer absence of a remote effect from an absent receipt. There is no automatic retry/fallback or authorized-retry command.

## Cancellation

```powershell
$c = & $p -X utf8 -m imagegen_service --state .manual04-cancel-state submit fixtures\two-colors | ConvertFrom-Json
& $p -X utf8 -m imagegen_service --state .manual04-cancel-state cancel $c.task_id
& $p -X utf8 -m imagegen_service --state .manual04-cancel-state worker-once --task-id $c.task_id
```

Before-claim cancel: zero calls. Cancellation after an effect began may leave a receipt/asset, but stops later effects and prevents export. A cancelled unknown receipt stays unknown on reconciliation (quarantined). This is not remote cancellation/refund. Cancellation of an already succeeded task is a no-op. Hard termination can leave `worker.lock`; do not remove it without confirming no writer exists. Partial immutable files fail closed; no automatic repair.

## Retained acceptance / review

- `run_acceptance04.py` executes the full tests and 40 further exact CLI commands with private state/output for this attempt. It refuses to overwrite `attempt-04/evidence-final`.
- Final evidence: `evidence-final/01.log`–`41.log`, `commands.json`, `summary.json`; final source/contract/test/fixture hashes in `SOURCE-HASHES-FINAL.json`.
- Preliminary evidence remains under `evidence/` with its own source snapshot; it is superseded because independent re-review found a bool/int equality validation gap, subsequently fixed and regression-tested.
- `REVIEW.md` retains initial findings and final reviewer assessment. `PRESERVATION-FINAL.json` verifies attempt-03 report/evidence/hash files unchanged.
- `SYNC-MANIFEST.json` is a metadata-only allowlist for reports and command/test logs. It neither performs synchronization nor includes source contents, database files, environments, generated images or credentials. Do not add state/export/venv paths to it.

## Trust boundary, adapters and bridge

**Trusted single-user local filesystem; tenant IDs/task IDs/digests are not tenant authentication or authorization.** Hashes detect consistency/corruption, not origin or permission. Consumers need external trusted identity/ACL and current-catalog acceptance before production use. State root/SQLite/worker lock remain trusted local resources; no hardened multi-tenant service is claimed.

Only fake generation, fake logical-R1 local storage and fake imagehost are implemented/tested. Real model, real storage and real imagehost adapters are **unimplemented and unverified**. R1 protocol is **unconfirmed** and is **not R2/S3**. `worker-once --mode real` must exit 2 with `R1_PROTOCOL_UNCONFIRMED`; do not configure around that gate.

**No actual catalog-to-independent-program bridge exists.** The current input is a manually supplied filesystem package/fixture. There is no catalog producer, selection import/database integration, authenticated transport, automated dispatch or result return bridge. This attempt did not modify selection workspace or introduce business decisions about real providers, URLs, approvals, profiles, costs or quality.

Restricted canonical profile: ASCII object keys, safe integer values, Unicode scalar strings; floats rejected, full RFC8785/JCS not implemented. PNG subset: bounded 16 MiB/four-million-pixel noninterlaced 8-bit RGB/RGBA, no JPEG/WebP/animation. Windows symlink test may skip without OS privilege; do not treat that as passed. Fake visual output is not model/image quality acceptance.
