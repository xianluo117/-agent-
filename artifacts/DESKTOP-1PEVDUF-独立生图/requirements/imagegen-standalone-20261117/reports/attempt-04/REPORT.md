# Independent Imagegen — attempt-04 review and fresh offline acceptance

Requirement/task: `imagegen-standalone-20261117`; host B-PC / `DESKTOP-1PEVDUF`; deadline 2026-11-17 15:00 Asia/Shanghai.

## Goal / Completed with commands / Overall / Next

### Goal
Independently inspect actual implementation and evidence, fix concrete defects without new business decisions, and re-accept the small offline CLI against exact final content hashes. Preserve attempt-03 evidence. Do not represent fake E2E as whole-project completion.

### Completed with commands

1. Independent reviewer `8b55a594-0687-4b4e-8a7a-03fdbe4e8ce1` read actual source, schemas, tests and all 15 prior command logs, computed hashes and reported defects. Reviewer wrote **only `attempt-04/REVIEW.md`**, retaining initial and follow-up findings plus final assessment. Prior implementation narration was not review evidence.
2. Fixed six findings (including one caught during re-review); added ten regression test methods. No contract version, provider choice, strategy, business approval, quality threshold or retry authorization policy was newly decided.
3. Ran final full acceptance with:
   ```powershell
   .\.venv\Scripts\python.exe -m py_compile run_acceptance04.py
   .\.venv\Scripts\python.exe -X utf8 run_acceptance04.py
   ```
   Final runner exit **0**, completion **2026-11-17 12:36:01 Asia/Shanghai**. It executed **41 exact commands**, including:
   ```text
   -m unittest discover -s tests -v
   -m imagegen_service validate-input fixtures/two-colors
   -m imagegen_service --state <new-state> submit fixtures/two-colors
   -m imagegen_service --state <new-state> worker-once --task-id <task>
   -m imagegen_service --state <new-state> status <task>
   -m imagegen_service --state <new-state> export <task> <new-export>
   -m imagegen_service verify-export <new-export>
   ```
   All full absolute commands, cwd, start times, expected/actual exits and raw UTF-8 stdout/stderr are retained in `evidence-final/commands.json` and `01.log`–`41.log`. This executes the README CLI sequence with fresh dedicated state/export directories; prior state was not reused.
4. Full suite: **31 tests run, 30 passed, one skipped** (Windows symlink creation privilege unavailable). No failing tests. Nominal two-color/six-slot output verifies. Duplicate submit/repeated worker stays at **6 generation / 6 storage / 6 imagehost intents**.
5. Every phase's lost receipt was recovered via read-only reconciliation, then completed, **exported and independently verified**, with final **6/6/6 intents**. Cancel-before-claim produced zero intents; cancel-after-unknown retained one generation intent, quarantined receipt and blocked export. Two-connection deterministic race regressions pass.
6. Verified **118 attempt-03 report/evidence/hash files unchanged**. Exact proof is in `PRESERVATION-FINAL.json`. Attempt-03 `SHA256SUMS` remains byte-identical; it is a historical inventory, so its source entries intentionally no longer describe the corrected current source. Original report/evidence files were not edited.

### Overall
**The reviewed offline CLI slice passes the recorded acceptance. The entire Independent Imagegen project is NOT complete.** Independent final reviewer verdict is **PASS for the documented trusted-single-user offline fake-adapter slice only**, with F1–F6 resolved. Reviewer recomputed all 20 source entries, all 41 log hashes, all 118 preservation entries, and separately ran read-only consumer checks on all four final exports. Exact bindings and material limitations are in `REVIEW.md`. Source stayed unchanged throughout the final run. Neither unit tests nor deterministic fake output prove real-provider quality, authentication, power-loss safety or production readiness.

### Next
Business confirmation is required for R1 provider/protocol and approved test scope; model profile/budget/quality and imagehost identity/query behavior; catalog bridge ownership/contract handoff and current-generation acceptance. No paid API, remote upload, deployment or production mutation is authorized by this offline pass. Do not implement real provider choices or automatic retry policy without explicit confirmation.

## Actual session, workspace and skills

- Actual continued main session: `session-1bd84745-5727-4136-9ade-90f2d20235ed`; this attempt did **not** claim a new runtime session.
- Cwd/write root: `D:\Code\imagegen-standalone`; host rechecked as `DESKTOP-1PEVDUF` at 12:26:01 +08:00. Existing files belong to same requirement; previous writer was reported complete and matching-process inspection found only the inspection shell.
- Private executable: `D:\Code\imagegen-standalone\.venv\Scripts\python.exe`, Python 3.12.0, standard library only. No new dependency or shared selection venv.
- Catalog reviewed by main agent and required of reviewer: browser-skill, design-taste-frontend, diagnose-windows-sandbox-acl. None matched backend source review; no unnecessary skill loaded. No denial requiring ACL repair occurred.
- No selection workspace modification, secret/ERP/environment configuration reading, remote upload/model request, SSH, deploy, commit or push. All text file operations specify UTF-8 or intentionally operate on raw bytes for hashing/assets.

## Findings and fixes

| Finding | Concrete defect | Fix and regression |
|---|---|---|
| F1 | Consumer accepted coherently rehashed execution inconsistent with frozen request | Independently reconstruct complete execution: task/input/job/color/generation/slot/strategy, ordered source/parent asset identities and hashes, full prompt/hash/model profile/parameters; compare canonical bytes and digest |
| F2 | Publication receipt could reference another valid asset/job | Bind implemented fake storage/host asset to generation descriptor and validate fake provider request ID, object key/version/checksum, remote ID/revision/local URL/target config |
| F3 | `reconcile_only` error enum not accepted by result schema; recovered export verification failed | Use existing `manual` enum; no automatic retry introduced. All three recovered exports now pass schema/consumer checks |
| F4 | Refresh could overwrite concurrent cancellation; export ignored cancel flag | SQL update evaluates current cancellation flag atomically; export independently rejects cancelled flag; second SQLite connection regression |
| F5 | Cancellation while reconciliation query was in flight could attach late receipt | Recheck cancellation in an immediate write transaction before persisting recovered receipt; late receipt remains unknown/quarantined |
| F6 | First F1 fix used Python dict equality (`True == 1`), allowing type substitution | Canonical-byte comparison distinguishes JSON booleans/integers; slot and model-seed substitution regression |

Additional bounded hardening: result asset file size checked before byte read; submit/validate-input inspect root/manifest reparse paths before resolving away link identity; export validates the complete prepared package before atomic rename. No historical source migration/state repair was performed. Old attempt-03 recovery state with old error enum is preserved, not automatically rewritten.

Changed runtime source: `imagegen_service/{__main__,adapters,consumer,service}.py`. New test/runner: `tests/test_review_regressions.py`, `run_acceptance04.py`. Existing schemas, canonicalizer, PNG decoder, fixture and prior test files remained unchanged. `finalize_attempt04.py` generates report checksums/allowlist only, not service behavior.

## Exact final hash binding

`SOURCE-HASHES-FINAL.json` contains 20 actual source/schema/test/fixture/README/dependency/runner file SHA256s captured before and checked after final acceptance. Its file SHA256 is:

```text
f31793857ff9e76b21c284cc768732318f2176edb46af671449df371b242eb7d
```

Key changed contents:

| Path | SHA256 |
|---|---|
| `imagegen_service/consumer.py` | `15ca7f7b27e6f396e9f3a641b048fae5f507594e97e7f555391122a8ba1a852f` |
| `imagegen_service/service.py` | `b2937c1a467020dbb5b77ae638f20fa3c4e724a6c27cc97ceba692832718a321` |
| `imagegen_service/adapters.py` | `e32b578fc15cdc5e5919ff598f62905244fd599dc57c7d0aea8ef7c843267658` |
| `imagegen_service/__main__.py` | `019029b80389710a2cfe20deae021f1eda8a78e0f4066fe20e02ea6a40b96613` |
| `tests/test_review_regressions.py` | `accb5d1e24945c34ea8cf1796e7b55ca0ae83dfe7a69ad73d9bee2111af3906a` |

Final reviewer independently checks the same actual hashes and command logs. `SHA256SUMS.txt` inventories final source and report/log files; it excludes state/database/environment files, itself and SYNC-MANIFEST to avoid circular hashes. `SYNC-MANIFEST.json` contains only explicit report/test-log paths, lengths and hashes, including the checksum report; it excludes source contents, databases, environments, fixtures/images/exports and credentials. **No actual synchronization or upload is performed.**

## Final evidence map

| Logs | Case | Exit/count result |
|---|---|---|
| 01 | full unittest suite | exit 0; 31 run, 30 pass, one skip |
| 02–09 | README validate/submit/worker/status/export/verify/repeat | exit 0; six jobs; 6/6/6 intents unchanged on repeat |
| 10 | real mode gate | expected exit 2; R1 protocol unconfirmed |
| 11–17 | generation receipt loss, no-repeat, reconcile, finish, export/verify | all exit 0; final 6/6/6 |
| 18–24 | storage receipt loss through verified recovered export | all exit 0; final 6/6/6 |
| 25–31 | imagehost receipt loss through verified recovered export | all exit 0; final 6/6/6 |
| 32–35 | cancel before claim, worker, forbidden export | zero intents; export expected exit 2 |
| 36–41 | cancel unknown, reconcile, worker, forbidden export | one generation intent; unknown quarantined; export expected exit 2 |

A preliminary attempt-04 run (`evidence/`, 41 commands, 30 tests/one skip) also completed exit 0 but was superseded by F6 discovery. Its logs and `SOURCE-HASHES.json` were preserved rather than overwritten. Only `evidence-final/` and `SOURCE-HASHES-FINAL.json` establish final acceptance. All relevant background jobs were collected; attempted cancellation of preliminary acceptance found it had already completed exit 0, so no process was killed.

## Explicit limitations / bridge status

- **No actual catalog-to-independent-program bridge exists.** Current input is a manually supplied local filesystem package or fixture; no catalog producer, authenticated transport, automated dispatch, selection import/database coupling or result-return bridge was implemented. Neither this report nor fake E2E proves catalog interoperability.
- Real model, real storage and real imagehost adapters remain **unimplemented and unverified**. R1 protocol remains **unconfirmed and is not assumed to be R2/S3**. Only fake adapters and explicit real-mode refusal were tested.
- Trusted single-user filesystem boundary. Tenant/request IDs and digests provide consistency/idempotency, **not tenant authentication/authorization**, source authenticity or current-catalog authorization. State root, SQLite and lock remain trusted resources.
- Restricted canonical domain is not full RFC8785/JCS: ASCII keys, safe integers, Unicode scalar strings, no floating-point values; boolean/integer distinctions now enforced during consumer execution comparison.
- PNG decoder supports bounded noninterlaced 8-bit RGB/RGBA subset; no JPEG/WebP/animation. Actual decode/bounds are exercised, but Windows symlink creation was skipped and adversarial filesystem swaps are not defeated by path checks.
- Single-writer lock is fail-closed; stale lock after hard kill requires manual no-writer verification. Intent/receipt fault injection and SQLite second-connection interleavings are tested, not OS power loss, true distributed cancellation or remote receipt consistency. An already claimed effect can finish after cancellation; no remote cancel/refund is promised.
- Historical receipt objects remain provider-extensible at schema level; implemented fake semantics are checked by consumer. No production quality, SSRF networking, ACL installation, signed packages, UI or service deployment is supplied.

## Process notes

Tool schema required sandbox metadata fields, so write/edit/pwsh calls still carried workspace-write/justification despite requested omission. No optional-metadata rejection occurred, no identical invalid-parameter retry loop, no policy-denial bypass and no broader access request. One reviewer message used a mistyped agent ID, returned unavailable, and was corrected to the existing reviewer's ID. These are recorded rather than represented as perfect procedural compliance.
