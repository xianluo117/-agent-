# Attempt-06 — CLI-first interoperability kit delivered

Requirement/task: `imagegen-standalone-20261117`; independent Imagegen; deadline 2026-11-17 15:00 Asia/Shanghai.

## This turn goal / completed / overall / next

### Goal
Deliver a compact runnable interoperability kit for the confirmed architecture: **two independent programs, versioned task/result packages, CLI offline handoff FIRST**. Reuse reviewed core/contracts, do not build HTTP/MCP or a catalog database bridge. User changed acceptance to offline tests/mock plus necessary review; real-provider prerequisites are not blockers for this delivery.

### Completed
- Added explicit-field producer/downstream sidecar `handoff_tool.py`. It imports no imagegen internal modules and queries no database. `freeze` accepts the existing manifest shape with only derived content/digest fields omitted, copies local assets, runs existing CLI validation, then atomically publishes a new request package. `consume` verifies export through CLI, binds it to the producer's original expected package and emits an idempotent application-local consumption receipt.
- Added `examples/handoff/draft.json` with two small fake PNGs and explicit tenant/request/product/color/asset/role/dependency/template/destination fields. No authoritative organization/tenant/color/asset mapping is guessed; opaque upstream snapshot/plan/analysis commitments are preserved.
- Added `HANDOFF.md` (non-README) documenting frozen v1.0.0 input/result/cancel contracts, canonical profile and digest formulas, paths/hash/version links, same-color/same-generation role ordering, duplicate/conflict, query-before-retry, unknown/cancel, downstream binding, unsupported behavior and clearly future-only HTTP mapping.
- Added 12 handoff tests and fresh `run_handoff06.py` demo. Full suite and command-level handoff completed at **2026-11-17 14:22:06 Asia/Shanghai**, exit 0.
- Independent read-only reviewer found one new-kit defect, parent fixed it, regression passed, and final reviewer issued **PASS for accepted offline CLI scope**, bound to exact final sources and command evidence.

### Overall
**Offline tests passed; real integration not executed.** This CLI deliverable is complete under the changed acceptance. It is not a claim that real provider integration, production catalog automation or the entire future project is complete. Missing real adapters/automatic catalog mappings remain honest unimplemented features, **not blockers** for this accepted delivery.

### Next
The other producer program can construct packages from explicit approved values using this sample or implement the documented boundary independently. It can consume verified results without importing imagegen internals or querying its database. Authoritative catalog mapping and real model/R1/imagehost integrations are separate future work when requested. Thin async HTTP is a future phase; MCP optional outer tool later. Neither is implemented now.

## Actual session / host / workspace / preservation

- Actual continued session: `session-1bd84745-5727-4136-9ade-90f2d20235ed` (existing implementation session, no new-session claim).
- Host `DESKTOP-1PEVDUF` / B-PC, cwd `D:\Code\imagegen-standalone`, rechecked at 14:12:34 +08:00. Workspace belongs to same requirement. Matching writer command-line inspection found only the inspection shell before changes.
- Private executable `.venv\Scripts\python.exe`, existing Python 3.12, standard library only. No installs/dependency changes or real environment investigation.
- Reviewed core `imagegen_service/*.py`, existing `contracts/*.json`, existing tests, fixture generator and README were **not edited**. All **20** previously reviewed source entries still match attempt-04 manifest; its SHA256 remains `f31793857ff9e76b21c284cc768732318f2176edb46af671449df371b242eb7d`. All **95** prior attempt-04 sync-listed report/log files verified unchanged before and after fresh acceptance. Prior attempt-03/04/05 evidence was not overwritten or rerun.
- Available skills were assessed, including later catalog additions find-skills/readme-crafter-skill. No browser/frontend/ACL issue, skill-install request or README rewrite was undertaken. Task-specific HANDOFF docs were used; reviewer assessed the catalog likewise.
- No catalog/ERP tree access, secrets/environment contents, SSH, Git commit/push/merge, deploy or network/paid API. Writes remain inside this workspace. Tool calls supply meaningful workspace-operation descriptions where the exposed schema requires metadata; no access denial or wider-mode escalation retry occurred.

## Exact source additions

No existing reviewed source was changed. New deliverable files:

| File | Purpose | Final SHA256 |
|---|---|---|
| `handoff_tool.py` | producer freeze + expected-request-bound downstream consumption | `9790f2ceb4998fc2f7ec94e50a48eaf7bed345c6ba0efb5eded7f7e40aa5f36f` |
| `HANDOFF.md` | frozen package protocol and two-program operating guide | `506bf50a4f08461207a7c9c4b411a937b6212d4c4eef9398282dacef24b8cc62` |
| `run_handoff06.py` | fresh exact-command offline acceptance runner | `2afc3a9fc1049d298b3ac2adc005ce2ece27fa80ec51a3137ece8e79486bd44c` |
| `tests/test_handoff.py` | 12 new interoperability regression tests | `ee413b67a5c43ea44ab95a6cfa6953635e9b36e7cf3339c898d99bcc430918a7` |
| `examples/handoff/draft.json` | explicit two-color/six-slot producer draft | `ef70f2e2da5de3eeb7c4dcb44239e74e4a7409ff33295989c279eaf30809f510` |
| `examples/handoff/assets/spec-blue.png` | fake producer asset | `59bec2dfdb20c47f5240fcf16c2e50aae71859b7b19ea47c4e40e0d02f052bbb` |
| `examples/handoff/assets/spec-red.png` | fake producer asset | `1317a00746ee51b522203186d965d7c0e08d001ed57c405cefb009c25bd53367` |

New attempt-06 reports: `REPORT.md`, `HANDOFF-USAGE.md`, `REVIEW.md`, `SOURCE-HASHES.json`, `SYNC-MANIFEST.json`; exact logs and new demo packages/state below `evidence/`. Generated bytecode caches are not source deliverables. No second task/result schema, generation service or shared catalog configuration was created.

Final manifest covers **21** source/schema/test/example/doc files and was checked unchanged throughout acceptance:

```text
56db9329c7def629e851f5d40872627a82fa7a0089e2fca6b0334c8201e3910d  SOURCE-HASHES.json
526f4a920e109460a8f5139bea73e3d92cb1b089c9bff4fcf4d889f6106529a0  evidence/commands.json
32690fa8176abb3f47e523264e3c050f43c906ea368c84cdf3c3f6ebc558a0fd  evidence/summary.json
```

## Tests, exact commands and observed outcomes

Syntax checked immediately after source writes/fixes using private Python `py_compile`. Focused test command:

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -m unittest discover -s tests -p test_handoff.py -v
```

**12 tests passed**, exit 0. Full acceptance command:

```powershell
.\.venv\Scripts\python.exe -B -X utf8 run_handoff06.py
```

Exit 0. It runs **43 tests: 42 passed, one skipped** because Windows does not grant symlink creation. New tests cover no internal producer imports, canonical vectors/type distinctions, explicit field preservation, deterministic freeze, unsupported input/result versions, supplied wrong hash, missing tenant rejection without guessing, traversal/Windows aliases, existing destination preservation, actual PNG decode rejection, expected-request/result mismatch, idempotent consumption, and unverified optional publication exclusion. Existing suite continues to cover all three receipt-loss phases, cancellation races/late quarantine and immutable asset validation.

The runner executes **29 exact commands: 22 expected successes, seven expected exit-2 rejections, zero unexpected exits**. Logs include full argv/cwd/start time/stdout/stderr/exit and SHA256 in command index.

| Logs | Actual operation | Result |
|---|---|---|
| 01 | `-m unittest discover -s tests -v` | 43 run; 42 pass; one OS privilege skip; exit 0 |
| 02–10 | external producer freeze → validate → submit → pending status → worker → succeeded status → export → independent verify-export → downstream consume | each exit 0; six jobs and six consumed items |
| 11–13 | identical resubmit, repeat worker, repeat consumption | same task; generation/storage/imagehost stays 6/6/6; receipt reused |
| 14–15 | produce changed batch/content with SAME tenant/request ID, submit | changed package valid; submit exits 2 `REQUEST_DIGEST_CONFLICT` |
| 16–17 | unsupported input version validate + submit | both exit 2 |
| 18–19 | copied package with damaged raw asset bytes validate + submit | both exit 2; content/hash rejection |
| 20–21 | unsupported result version verify + consume | both exit 2; no forbidden consumption output |
| 22 | original task status after rejected requests | still succeeded, 6/6/6 intents |
| 23–29 | new private state, simulated lost storage receipt, repeat worker, query/reconcile, resume, export/verify | no repeat intent; recovered 6/6/6 and valid six-job result |

Task ID: `12c60e620c176befe8011d61cc1aac2cc16a12952e43366ab5c105aa80978194`.

Fresh output locations:
- `evidence/external-request/`: immutable request + READY + copied PNGs.
- `evidence/exported-result/`: original input, original assets under source/, execution manifests, generated/publication assets, result + READY.
- `evidence/downstream-consumed.json`: six-item local application receipt bound to original request; no catalog/database mutation.
- `evidence/recovered-result/`: verified result after storage receipt-loss recovery.

No failed acceptance run occurred. Expected invalid cases are intentional failures. Full command detail is in the numbered logs rather than shell-history claims.

## Independent review and actual fix

Reviewer `206c5ec7-5a69-46c3-8932-fd067fbbf8af` read actual contracts/core/new source/docs and fresh evidence, writing **only `attempt-06/REVIEW.md`**. Initial findings are preserved there.

**F06-1:** initial new downstream summary copied any truthy publication receipt, including an optional destination not validated by the existing consumer. Parent fixed the sidecar to copy **only required destinations**. New regression constructs a coherently rehashed forged optional host receipt and verifies it is excluded. No core/schema modification was needed. Reviewer also emphasized binding against original expected request rather than only echoed input; sidecar implements this and tests unrelated-result rejection.

Final reviewer independently recomputed all 21 source hashes and all 29 log hashes/exits, inspected payload assertions, and ran read-only `verify-export` with `-B` on both retained exports. Both exit 0, valid six jobs, authentication not provided. Verdict: **PASS for accepted offline CLI scope**. Review is bound to the final hashes above; no source changes followed review.

## Delivering the two separate programs

Use root `HANDOFF.md` for detailed contract and report `HANDOFF-USAGE.md` for quick start. Producer supplies explicit fields and local assets, then passes complete frozen package to independent CLI. Worker owns its private state. Receiver verifies result and matches original request before creating its local summary. The demo is runnable now; a catalog DB-specific bridge is neither required nor claimed.

`SYNC-MANIFEST.json` is an explicit allowlist of this attempt's reports and command/test logs with SHA256 and relative paths. It contains **no source contents, state/DB files or asset-tree mirroring**. Source hashes appear only as report metadata. No upload/sync to A was performed; the manifest is local transfer guidance, not a deployment action.

## Unresolved features (not blockers for accepted CLI scope)

- Real model, real object storage and real imagehost adapters are unimplemented/unverified. R1 logical name is retained; provider/protocol unconfirmed, **not R2/S3**. No real PG/model/bucket/host environment was investigated.
- No automatic authoritative catalog org/tenant/product/color/SKU/asset mapping or result attachment. The explicit package producer/consumer kit is implemented, not a catalog database bridge.
- HTTP asynchronous API and MCP are **not implemented**. HANDOFF endpoint table is future mapping only.
- Trusted local single-user filesystem, not tenant authentication/authorization or signed provenance. Hashes do not prove current catalog approval/visual quality. No hostile concurrent-swap or power-loss assurance; manual stale-lock recovery remains deliberate.
- Restricted canonical JSON and PNG subset, no JPEG/WebP/animation/full JCS; no automatic unknown retry/model fallback. Optional receipts are not promoted to verified output. Real transformations/receipts require future approved adapters/validation mappings.

**Acceptance statement: offline tests passed; real integration not executed.**
