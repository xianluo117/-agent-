# Attempt-06: deliver and run the two-program handoff

**Offline tests passed; real integration not executed.** CLI-first two-program/package delivery is the accepted scope. No HTTP/MCP implementation, real provider environment or catalog DB bridge is needed to run this delivery.

## What each program owns

1. **Producer/downstream program:** authoritative explicit field choices; local draft + asset bytes; original frozen request association; result receipt and eventual business attachment. The reusable sample is `handoff_tool.py` with `freeze` and `consume`. It imports no imagegen internal module and queries no database.
2. **Independent imagegen program:** existing `python -m imagegen_service` CLI, private SQLite/state, versioned input validation, worker stages, immutable result export and independent consumer verification.
3. **Boundary:** only complete versioned filesystem packages. No shared application configuration, selection database or venv. The sidecar invokes CLI validation as another process; a different producer implementation can emit the same wire format without using Python internals.

## Quick start — NEW directory only

Run from `D:\Code\imagegen-standalone` on `DESKTOP-1PEVDUF`:

```powershell
$p = '.\.venv\Scripts\python.exe'
New-Item -ItemType Directory -Path .handoff-own06
& $p -B -X utf8 handoff_tool.py freeze examples\handoff\draft.json .handoff-own06\request
& $p -B -X utf8 -m imagegen_service validate-input .handoff-own06\request
$t = & $p -B -X utf8 -m imagegen_service --state .handoff-own06\state submit .handoff-own06\request | ConvertFrom-Json
& $p -B -X utf8 -m imagegen_service --state .handoff-own06\state status $t.task_id
& $p -B -X utf8 -m imagegen_service --state .handoff-own06\state worker-once --task-id $t.task_id
& $p -B -X utf8 -m imagegen_service --state .handoff-own06\state export $t.task_id .handoff-own06\result
& $p -B -X utf8 -m imagegen_service verify-export .handoff-own06\result
& $p -B -X utf8 handoff_tool.py consume .handoff-own06\result .handoff-own06\request .handoff-own06\consumed.json
```

Use a never-used directory. The retained acceptance directories are evidence, not scratch directories. Existing package/export destinations are never overwritten. Python is private `.venv`, standard library only, no install/download required.

### Actual example output from retained run

```json
{"input_digest":"ea525753d96b6f69b69654239ce24b22120fb4fd07634eadf3f9dd54a4f4d165","jobs":6}
```

Submit returned task ID:
`12c60e620c176befe8011d61cc1aac2cc16a12952e43366ab5c105aa80978194`

Downstream consume returned six items and result ID:
`42a824d47d28cd38f4697dc84662bd5089fd082327b0cdd4a2bc039ae3c59996`.

Repeated submit reused the task, worker phase-intent totals remained generation/storage/imagehost **6/6/6**, repeated consume returned `reused=true`. Changed delivery batch with same tenant/request ID produced `REQUEST_DIGEST_CONFLICT`, exit 2.

## Edit a producer-owned draft, not the schema

`examples/handoff/draft.json` is the existing `imagegen.input/1.0.0` manifest with derived fields omitted. Supply all business IDs, source/confirmation/generation, stable color/SKU/asset associations, templates/roles/dependencies and destination versions explicitly. It is synthetic example data, not authoritative catalog mapping.

The tool fills only:
- Root `input_digest`.
- Asset raw-byte SHA256, length, MIME and dimensions.
- Plan-slot/job `prompt_template_digest`.

Provided derived fields are verified, not silently replaced. Asset paths are relative to draft directory and copied to identical request-relative paths. Full decoding and semantic validation use the existing CLI before READY + atomic publication. Unsupported versions/hashes/paths/roles fail. Upstream snapshot/analysis/plan digests remain supplied opaque commitments, never guessed.

See root **`HANDOFF.md`** for frozen canonical digest formulas, exact required field groups, package layout, role/parent semantics, unknown/cancel behavior and explicit future-only HTTP mapping. The existing three schema files are unchanged; there is no competing service/schema.

## Consumption and recovery

`consume RESULT_PACKAGE ORIGINAL_REQUEST_PACKAGE NEW_RECEIPT.json` first validates the original request and verifies the result, then matches tenant/request/input digest/snapshot/generation against that original request. It emits only verified required publication phases. `consumed.json` is an application-local receipt, not another wire contract. Its asset paths resolve against the **retained RESULT_PACKAGE**, not the receipt file's directory; caller must retain that association. This sample does not attach anything to a catalog/database.

For unknown receipt state:

```powershell
& $p -B -X utf8 -m imagegen_service --state <PRIVATE_STATE> status <TASK_ID>
& $p -B -X utf8 -m imagegen_service --state <PRIVATE_STATE> reconcile <TASK_ID>
& $p -B -X utf8 -m imagegen_service --state <PRIVATE_STATE> worker-once --task-id <TASK_ID>
```

These angle-bracket arguments are placeholders. Query/reconcile before considering retry: absent receipt is not proof of no effect. No automatic re-POST/fallback exists. Cancel stops later effects but is not a remote refund/cancellation promise; cancelled late unknown receipts remain quarantined. Success alone can export. Current CLI cancellation uses task ID; cancel JSON v1.0.0 is a frozen contract/helper, not a separate package-consuming command.

## Retained acceptance

- `evidence/external-request/`: produced two-color/six-slot input with copied fake PNGs.
- `evidence/exported-result/`: immutable result/source/execution/assets + READY.
- `evidence/downstream-consumed.json`: six-item expected-request-bound local receipt.
- `evidence/recovered-result/`: verified export after simulated lost storage receipt, no duplicate dispatch.
- `evidence/commands.json`, `01.log`–`29.log`, `summary.json`: exact command/cwd/time/exit/output.
- `SOURCE-HASHES.json`: exact final source/schema/test/example/doc hashes.

`run_handoff06.py` ran complete tests and this fresh flow. It refuses to overwrite its existing evidence directory. Use the quick start with a new manual directory for additional runs.

## Supported versus intentionally absent

Supported: explicit local draft→immutable request, version/hash/role/path checks, duplicate/conflict, durable unknown/reconcile/cancel, six-job fake generation/storage/host, verified result and downstream receipt. Supported images are bounded RGB/RGBA 8-bit noninterlaced PNG; canonical values are restricted ASCII-key objects/safe integers/Unicode scalars, not full JCS.

Not implemented: real model/storage/imagehost adapters, authoritative automatic catalog mappings/import, authenticated cross-host transfer, HTTP, MCP, tenant authorization, advanced retries or real-provider quality validation. **R1 remains unconfirmed, not R2/S3. These absences are honest feature limits, not blockers for the accepted offline CLI delivery.** Trusted local single-user operation and hashes are not source authentication/current-catalog approval. No paid calls, remote uploads or real infrastructure tests were executed.
