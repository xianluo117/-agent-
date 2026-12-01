# Independent review — attempt-06

## Scope and status

Initial inspection only; **final verdict pending new kit and fresh attempt-06 evidence notification**. Offline tests/mock plus review are sufficient for this acceptance. Real providers are not blockers. Architecture: two independent programs exchanging versioned packages; CLI first; HTTP/MCP not implemented.

Skill assessment: browser and frontend skills do not match this source/protocol review. No unexpected sandbox access denial occurred, so ACL diagnosis does not apply.

Reviewer inspected actual input/result schemas, contract implementation, CLI, service, consumer, fixture generator and existing tests. No state-producing tests executed. Only this report is intentionally written by reviewer.

## Initial findings (preserved)

1. **Consumer binding requirement sent to parent before kit review.** Existing `verify-export` proves internal package consistency against the embedded input, not that the package is the consumer's expected request. The new consumer must separately bind to the original produced input/package (or equivalent explicit frozen expected identifiers/digest). A valid unrelated export must be rejected. This is a requirement for the new boundary, not a request to modify initial core.
2. `selection_snapshot_sha256`, `plan.analysis_digest` and `plan.plan_digest` are opaque upstream commitments in the existing input contract. Producer must preserve explicit values, not invent snapshot/analysis mappings or imply these hashes were independently validated against unavailable upstream material.
3. Canonical profile is restricted JSON, not full JCS: ASCII keys, Unicode scalar strings, safe integers, sorted compact UTF-8; no floats, duplicate keys, nonfinite values. Input digest excludes itself; slot digest excludes its digest field. Execution digest separately binds resolved inputs and prompt.
4. Result paths have distinct roots: frozen source assets below `export/source`; generated assets below export root. Both must remain relative-path checked. Core `safe_path` rejects traversal, colon/ADS, backslashes, and symlink/reparse ancestry.
5. Existing read-only CLI `validate-input` and `verify-export` avoid Service construction. Other CLI commands construct writable state. Reviewer will not run those commands.
6. Existing tests create temporary directories/state; reviewer will inspect fresh parent-run logs rather than run them under read-only scope.

## New-kit initial defect (sent promptly; resolution pending)

**F06-1 — Unverified optional publication copied to consumption receipt (medium).** Initial `handoff_tool.py:182` copied every truthy storage/image_host receipt. Existing `verify-export` verifies only generation and required destinations; the result schema permits arbitrary objects for optional receipts. Therefore a storage-only valid export with a coherently READY-rehashed forged optional image_host receipt could pass CLI validation and have the unverified publication copied into the local receipt. Requested fix: include only required destinations (or independently reject optional receipts), with regression coverage. No core modification needed.

Expected-package binding is present and correct in the first kit inspection. Explicit example draft retains IDs, ordered refs, templates and opaque upstream commitments; it does not infer mappings. Producer derives byte hashes/metadata and canonical digests, verifies supplied derived values rather than silently replacing them, and publishes only after the separate CLI validator succeeds. Additional documentation request: clarify that receipt asset paths resolve against retained result export, not receipt directory.

## Initial exact SHA-256 baseline

```text
059ead3fbed76718be0c96cc950de41851269540a85039735e253f780308ce7f  contracts/cancel.schema.json
41171d7c0979bb6b26ed1ac32cba89f39f52f09b03d6bf0a19a642e48a9431d1  contracts/input.schema.json
62aa2acad76ec1702c58d59c36dccc7c426733bf97f8bd12af6e371c41cfab5c  contracts/result.schema.json
e32b578fc15cdc5e5919ff598f62905244fd599dc57c7d0aea8ef7c843267658  imagegen_service/adapters.py
15ca7f7b27e6f396e9f3a641b048fae5f507594e97e7f555391122a8ba1a852f  imagegen_service/consumer.py
a3d59baf6fcffff884cca7cf6ed9d7abd2e2b12f5955ae7aeef5ddd90279c6bb  imagegen_service/contracts.py
b2937c1a467020dbb5b77ae638f20fa3c4e724a6c27cc97ceba692832718a321  imagegen_service/service.py
e68d5e4bcf924e68a6b194a4f1e9e897bcbadcdf2fba8982243ce8ba00b13c21  imagegen_service/__init__.py
019029b80389710a2cfe20deae021f1eda8a78e0f4066fe20e02ea6a40b96613  imagegen_service/__main__.py
b867827d3063e4a09b94c6321db55c7aa78ff373ba7f45a77db1bd3a8c1b9944  tests/test_contracts.py
accb5d1e24945c34ea8cf1796e7b55ca0ae83dfe7a69ad73d9bee2111af3906a  tests/test_review_regressions.py
b2ed27fe8f43f011354acb4fbba8682fd90a34998d57232a2445d0537617668c  tests/test_service.py
dffed0d3f39641761dc39c5945a35529d9d7a901a866ead2f84934451c2426b6  make_fixture.py
```

Final review will bind the new source hashes and actual fresh logs; no prior-attempt narration is acceptance evidence.

## Final review — PASS for accepted offline CLI scope

The initial pending statements above are historical. **Final verdict: PASS — offline tests passed; real integration not executed.** No unresolved blocking defect was found in the reviewed handoff kit. Missing real adapters or automatic authoritative catalog mapping are not blockers for this acceptance. HTTP remains future-only and MCP optional later; neither is implemented.

### Resolution and boundary review

- **F06-1 resolved:** final `handoff_tool.py:182` includes publication receipts only for `required_destinations`. `tests/test_handoff.py:130–141` constructs a forged optional imagehost receipt with recomputed READY and checks it is excluded. The actual fresh `01.log:25` records that regression passing. Initial finding above is retained.
- Original-package identity binding is implemented and has passing unrelated-request rejection coverage. Producer copies explicit identity/mapping data, preserving opaque upstream commitments, rather than guessing catalog fields.
- Producer has no imagegen imports; CLI validators run in a separate process. Full CLI acceptance exercises producer freeze → CLI validate/submit/worker/export → consumer. The source/test-level internal Service imports are confined to tests, not the producer implementation.
- Restricted canonical profile matches existing core. Optional computed fields are checked if supplied. Relative paths are rooted in draft/request/result as appropriate; sidecar adds Windows alias protections. `HANDOFF.md:85` now explicitly says consumption-receipt asset paths resolve against retained result package, not receipt directory.
- Runnable PowerShell commands document isolated Python, distinct state and package directories, and create-once destination requirements. Source review confirms staging publication only after CLI validation and no network integration.
- Updated skills (`find-skills`, `readme-crafter-skill`) do not match this protocol/source review; no skill-discovery or README audit was requested.

### Independently verified fresh evidence

Reviewer read the actual attempt-06 source manifest, commands index, test log and summary, then used a read-only Python `-B` check to recompute **all 21 source-entry hashes and all 29 log hashes**, compare recorded/actual exit markers, and inspect structured log payloads. All matched. Initial core/schema/test hashes above remain unchanged; `make_fixture.py` was separately rehashed and also matches the initial baseline.

Fresh execution window: `2026-11-17T06:21:17.716590+00:00` through summary completion `2026-11-17T06:22:06.222978+00:00`.

- `01.log`: 43 tests run, 42 passed, 1 skipped because OS did not grant symlink creation; exit 0. No claim of successful runtime symlink testing on this host.
- `02–10.log`: explicit producer package, validation, submission, six-job success, export validation and six-item consumption.
- `11–13.log`: same task on duplicate submit, worker calls still generation/storage/image_host = 6/6/6, consumption reuse true.
- `15–21.log`: seven expected exit-2 outcomes: request digest conflict, unsupported input version validation/submission, corrupted content validation/submission, unsupported result version validation/consumption. Error payloads were checked, not just exit codes. Forbidden consumption output is absent.
- `24–25.log`: lost storage receipt yields unknown; repeat worker preserves calls at generation=1/storage=1. `27.log`: recovery completes with 6/6/6 calls, not duplicate dispatch. `28–29.log`: recovered export and verification succeed.
- All 29 commands match their expected exits: 22 expected successes and 7 expected rejections, zero unexpected exits.

Reviewer additionally executed only these read-only CLI checks, with bytecode disabled, from workspace root:

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -m imagegen_service verify-export reports\imagegen-standalone-20261117\attempt-06\evidence\exported-result
.\.venv\Scripts\python.exe -B -X utf8 -m imagegen_service verify-export reports\imagegen-standalone-20261117\attempt-06\evidence\recovered-result
```

Both exited 0, returned `valid=true`, `jobs=6`, `authentication=not-provided`. Canonical result digests respectively:

```text
081eb9cbba0f0f27d8c72b0985829e6c426f717557e46febf68514886a3856c3  exported-result
16c56c1d6915aede26d137ece92391cf8b0e6a3dd2b195265d94f32fd64b4cad  recovered-result
```

### Exact final SHA-256 binding

The final verdict binds all source entries in `SOURCE-HASHES.json` at the exact raw hash below, plus the actual command/log set transitively bound by `evidence/commands.json`. Reviewer independently recomputed every referenced entry. These are fresh attempt-06 artifacts, not prior narration.

```text
56db9329c7def629e851f5d40872627a82fa7a0089e2fca6b0334c8201e3910d  SOURCE-HASHES.json
526f4a920e109460a8f5139bea73e3d92cb1b089c9bff4fcf4d889f6106529a0  evidence/commands.json
32690fa8176abb3f47e523264e3c050f43c906ea368c84cdf3c3f6ebc558a0fd  evidence/summary.json
ca9e9e8872d36556bdbed920b801b6a774391d4846dcf52cb23e1c77e790060d  evidence/downstream-consumed.json
9790f2ceb4998fc2f7ec94e50a48eaf7bed345c6ba0efb5eded7f7e40aa5f36f  handoff_tool.py
506bf50a4f08461207a7c9c4b411a937b6212d4c4eef9398282dacef24b8cc62  HANDOFF.md
2afc3a9fc1049d298b3ac2adc005ce2ece27fa80ec51a3137ece8e79486bd44c  run_handoff06.py
ee413b67a5c43ea44ab95a6cfa6953635e9b36e7cf3339c898d99bcc430918a7  tests/test_handoff.py
ef70f2e2da5de3eeb7c4dcb44239e74e4a7409ff33295989c279eaf30809f510  examples/handoff/draft.json
59bec2dfdb20c47f5240fcf16c2e50aae71859b7b19ea47c4e40e0d02f052bbb  examples/handoff/assets/spec-blue.png
1317a00746ee51b522203186d965d7c0e08d001ed57c405cefb009c25bd53367  examples/handoff/assets/spec-red.png
```

Limits retained: trusted single-user local filesystem, no authentication/signatures, no malicious concurrent swaps or power-loss assurance, restricted PNG and canonical JSON, no real-provider/visual-quality acceptance. Reviewer did not rerun state-producing tests or modify core, evidence, configuration or other projects; only this report was intentionally written.

