# Attempt-04 independent source review

## Initial review — preserved findings (before parent fixes)

Verdict: **changes required** for the offline slice. This is not a production/authentication review approval.

I independently read every `imagegen_service/*.py`, every `contracts/*.json`, both test modules, README, `run_acceptance.py`, and attempt-03 exact logs `01.log` through `15.log`. No implementation narration was used as evidence. No tests or service operations that write state were executed. No network, secrets, environment or selection workspace were accessed. Available browser/frontend/ACL skills did not match this backend review. Only this report is authorized for modification.

### Concrete bugs

1. **High — execution-manifest consistency is incompletely checked by consumer.** `consumer.py:32-44` verifies a self-consistent digest and only input digest/job/generation/color, plus a parent's hash at array index 1. It does not reconstruct task identity, slot, strategy, exact ordered inputs and roles/source asset hashes, prompt and prompt hash, model profile/parameters, or require the embedded execution digest to equal the selected key. A package with altered execution data, recomputed key and result READY hash can remain internally inconsistent with the validated frozen request and nevertheless pass. This is a consistency defect, not a request for signatures or tenant authentication. Require exact independently reconstructed execution equality and slot1 null parent.

2. **High — publication receipts are not bound to the generated image/job.** `consumer.py:45-53` verifies each asset individually and storage checksum against that same asset, not against generation. Replacing a publication asset descriptor with another valid package asset and adjusting its checksum passes. Receipt objects in `result.schema.json` are unstructured objects, and provider request ID/object key/host remote ID/URL/version are not checked at all. For the only implemented fake identity-transform adapters, require phase-specific receipt shape, execution-key identity and generation asset equality; validate fake-local host/object identities rather than treating a valid arbitrary PNG as proof of the right publication.

3. **High — recovered successful tasks export invalid results.** `service.py:204` appends `retryability='reconcile_only'`; `result.schema.json:217-223` permits only `never`, `manual`, `safe`. Reconcile preserves the errors. Export does not validate result schema, so after any ambiguous receipt and successful recovery it writes a result the consumer rejects. Attempt-03 logs 12–15 retain exactly this error value through recovery. Existing tests cover recovery but not recovered export verification. Align schema and implementation and test lost-receipt recovery → export → consumer for all three phases.

4. **Medium — concurrent cancellation can be overwritten during refresh.** `service.py:140-147` snapshots `cancelled`, computes status, then updates it without a transaction spanning that read and write. Another connection can cancel after the read and before the update, leaving `cancelled=1,status='succeeded'`. Export checks only status (`224-226`), so this cancelled task can export. Make refresh cancellation resolution atomic against the current DB flag and explicitly reject cancelled exports. Cancellation is intentionally outside the worker lock, so the documented single-writer worker lock does not exclude this race.

5. **Medium — reconcile cancellation quarantine check is stale.** `service.py:211-219` checks cancellation once before potentially multiple receipt queries; cancellation while query is in progress does not prevent committing that late receipt as succeeded. Recheck cancellation in the transaction that accepts each queried receipt. In-flight worker effects may finish by documented policy; this finding is specifically about reconcile accepting unknown late receipts after cancellation, contrary to the documented quarantine behavior.

Findings 1–5 were promptly sent to parent for fixes. No fixes were made by this reviewer. Findings are source-derived; no mutation-based repro was executed against disk.

### Other inspected boundaries and documented limits

- Input validation enforces exactly three jobs per known color; slot1 starts with a current-color-spec role and optional model reference; slot2/3 require that color's slot1 dependency and the same spec ID. Spec reuse across colors is rejected. Asset generation must equal source generation. An asset does not independently encode its color identity: the frozen job-to-spec binding is the trusted input association, not visual color recognition.
- Task identity is SHA256 of `[tenant_id, request_id]`; submission validates the incoming package before comparing input digest. Same digest reuses identity; changed digest fails. Task IDs are not tenant authorization, as explicitly documented.
- Each phase commits unknown intent and intent counter before adapter dispatch. Existing unknown status prevents automatic redispatch, including a pre-call interruption. Reconcile only queries receipts and missing receipts do not authorize retry. This logic applies to generation/storage/image_host; dispatch counts are not billing receipts. Ordinary exceptions preserve unknown. Hard-kill/power-loss behavior is not empirically established by these logs.
- Worker cancellation checks happen in the intent write transaction. Already-started effects may finish; later claims see cancellation. Existing test checks an in-generation synchronous cancellation and a cancelled unknown receipt, not real concurrent refresh/reconcile windows.
- Canonical domain is explicitly restricted, not full JCS: exact bool/int types, safe integers, UTF-8 scalar strings, ASCII object keys; JSON loading rejects duplicate keys, floats and nonfinite numbers. This is internally coherent for the documented subset.
- PNG inspection checks signature, compressed byte limit, CRC, initial/unique IHDR, supported RGB/RGBA 8-bit encoding, positive bounded pixel count, IDAT/IEND, bounded decompression with exact stream termination, and reconstructs all supported filters. Unsupported ancillary chunks/formats are deliberate exclusions. `verify_asset` reads whole files before PNG size checking; under a hostile-file resource model this is not bounded I/O, though the documented trusted local-state scope is narrower.
- `safe_path` rejects slash traversal, backslashes, ADS colons, symlink/reparse ancestry and components, nonregular files and resolved escape. Top-level package roots are resolved first in submit/consumer, so a root symlink is normalized rather than rejected there; input/result/READY manifests are read directly rather than via safe_path. Internal assets are guarded. Concurrent file replacement and malicious state-directory manipulation are explicitly outside the trusted single-user model; do not describe this as a hardened hostile package/state boundary.
- State is SQLite WAL/FULL with explicit close in CLI. Create-once files fsync, but no directory fsync/power-loss proof. Hard kill leaves worker.lock and requires deliberate manual intervention. Constructor initializes DB before worker lock; status can initialize a state directory. Export may leave an unpublished temporary directory on failure. These are operational limitations, not evidence of duplicate dispatch.
- FakeStorage query verifies the receipt asset, not existence/content of its separate object copy. No remote durability/authenticity claim is justified. Fake host never makes network calls; real mode explicitly fails closed without presuming R1 is R2/S3.

### Exact attempt-03 evidence assessment

`01.log`: 21 tests run, 20 passed, 1 skipped (OS symlink creation permission), exit 0. `02–09`: validated fixture, submission, six-job execution, status, same-request submission, no-op repeated worker, export and successful consumer; generation/storage/image_host counters remain 6/6/6. `10`: real mode correctly exits 2. `11–15`: storage lost receipt leaves 1 generation/1 storage intent, repeated worker does not increase counts, reconcile accepts receipt, final completion has 6/6/6. These logs do not export/verify the recovered result, do not bind their run to a recorded source hash, and do not test actual hard kills or concurrency. Unit source covers lost receipts for all three phases but pre-call absent receipt and restart only generation. Acceptance summary hardcodes test counts; exact unittest log, not that summary, is evidence.

### Initial exact source binding

SHA256 of each file's raw bytes was computed with `.venv\\Scripts\\python.exe -B -X utf8`. Aggregate is SHA256 of the UTF-8 concatenation of sorted lines `sha256 + '  ' + posix_relative_path + '\n'` for precisely the 13 files below:

**`15109f6575cb4f04ef49549ca6dc03d0d3fe4cde7b301aa8f774cafb2ff33ff7`**

```text
01a56226633c8a1ced0512fe1543987b481038afdcc1910d6949030d59f26518  README.md
059ead3fbed76718be0c96cc950de41851269540a85039735e253f780308ce7f  contracts/cancel.schema.json
41171d7c0979bb6b26ed1ac32cba89f39f52f09b03d6bf0a19a642e48a9431d1  contracts/input.schema.json
62aa2acad76ec1702c58d59c36dccc7c426733bf97f8bd12af6e371c41cfab5c  contracts/result.schema.json
e68d5e4bcf924e68a6b194a4f1e9e897bcbadcdf2fba8982243ce8ba00b13c21  imagegen_service/__init__.py
6ef1cdb116bc914e2f8d8c60b8bd1f6c4c6e1cac80781f420769b84acb18dc81  imagegen_service/__main__.py
2c1c0a95e451f936a6009a0c1ffe925257c8efc6728cc741bfaa5fc9c8073a06  imagegen_service/adapters.py
c039deda313339a1fec1c1adb6c917fe23eeb08dec43edbae186838f0eb8119d  imagegen_service/consumer.py
a3d59baf6fcffff884cca7cf6ed9d7abd2e2b12f5955ae7aeef5ddd90279c6bb  imagegen_service/contracts.py
78dd2699a8bf0b7ee243ed5c208325229fadc8a52080008cef42e25d4d26f657  imagegen_service/service.py
f4c29293dc3cddbb5da5d83d52aea65936a404ead51c54cb2de871380b0e0593  run_acceptance.py
b867827d3063e4a09b94c6321db55c7aa78ff373ba7f45a77db1bd3a8c1b9944  tests/test_contracts.py
b2ed27fe8f43f011354acb4fbba8682fd90a34998d57232a2445d0537617668c  tests/test_service.py
```

Final post-fix exact-hash review has not yet been requested or performed. Preserve this initial section when appending it.

## Follow-up finding during fix review — preserved

6. **Medium — Python boolean/integer equality weakened the initial F1 fix.** The first revision reconstructed the expected execution but compared Python dictionaries directly. `True == 1` and `False == 0` meant replacing slot 1 with `true` could pass without changing the digest. Reported promptly before final evidence acceptance. The subsequent actual source imports `canonical` and compares `canonical(execution) != canonical(expected)` at consumer line 59. The added `test_boolean_integer_substitution_rejected` mutates slot and model seed. Source inspection confirms this fix distinguishes canonical JSON types. The first attempt-04 evidence is superseded, not final-hash evidence.

Provisional post-fix inspection: F1–F5 plus F6 appear addressed in actual source. Final verdict awaits completed `evidence-final` and independent exact source/evidence hash verification. No source or test edits were made by this reviewer.

## Final independent review — exact source/evidence binding

**Verdict: PASS for the documented trusted-single-user, offline fake-adapter vertical slice. Initial findings F1–F6 are resolved in the reviewed final source. This is not approval for tenant-facing deployment, catalog integration or real external generation/publication.**

I re-read the changed service, consumer, adapters, CLI, new regression tests and attempt-04 acceptance runner; also inspected fixture producer and dependency lock. Unchanged core contracts/schemas/tests/README match their previously inspected hashes. Independently recomputed all **20** entries in `SOURCE-HASHES-FINAL.json`: every entry matches current raw file bytes. The exact SHA256 of that manifest is:

**`f31793857ff9e76b21c284cc768732318f2176edb46af671449df371b242eb7d`**

This is a raw JSON manifest-file hash, not the initial 13-file line-manifest algorithm. Its explicit path/hash mapping is the final source binding. Critical final hashes:

```text
15ca7f7b27e6f396e9f3a641b048fae5f507594e97e7f555391122a8ba1a852f  imagegen_service/consumer.py
b2937c1a467020dbb5b77ae638f20fa3c4e724a6c27cc97ceba692832718a321  imagegen_service/service.py
e32b578fc15cdc5e5919ff598f62905244fd599dc57c7d0aea8ef7c843267658  imagegen_service/adapters.py
019029b80389710a2cfe20deae021f1eda8a78e0f4066fe20e02ea6a40b96613  imagegen_service/__main__.py
accb5d1e24945c34ea8cf1796e7b55ca0ae83dfe7a69ad73d9bee2111af3906a  tests/test_review_regressions.py
aeed78742d6089b32c954af02a044cbb9f092b0c1f99b55ab05746a24d6bf818  run_acceptance04.py
```

### Fix disposition

- **F1/F6 resolved:** consumer independently reconstructs complete execution from validated frozen input and parent assets, including task, slot, strategy, prompt/hash, model and ordered roles/content IDs/hashes. It requires expected digest and canonical-byte equality, including the embedded digest. Slot1 parent must be null. The bool/int regression now explicitly exercises slot and seed substitutions.
- **F2 resolved for implemented fake adapters:** consumer binds publisher asset descriptors to generation, content ID to hash, targets and phase-specific fake receipt IDs/object key/version/host URL/revision. This verifies consistency, not authenticated provider execution. Generic receipt objects remain permissive in schema; malformed shape may raise an unpolished exception, but no acceptance bypass was found within this scope.
- **F3 resolved:** service emits schema-supported `manual`; recovered exports pass consumer, and export verifies the complete temporary package before publishing it by rename.
- **F4 resolved:** refresh SQL resolves status from the current `cancelled` flag atomically. Export separately rejects a true cancellation flag even if status is inconsistent. A second-connection cancellation regression covers the stale-snapshot window.
- **F5 resolved:** reconcile acquires an immediate write transaction and rechecks cancellation after querying and before saving a receipt. The second-connection query-window regression retains unknown and does not add calls.
- Additional bounded improvements confirmed: asset size/type/stat bound before reading; submit/validate-input and consumer top-level manifest/READY reads now use safe_path without resolving away package-root links first. State/output paths remain operator-controlled trusted filesystem paths, not a hostile multi-tenant storage sandbox.

### Independently verified final evidence

I read the complete command index and exact unittest log, then used a read-only Python verifier to recompute all **41** exact log SHA256s and check every log's command/CWD/start-time header and exit trailer against the index. Every exit equals its expected exit. Parsed log payload assertions independently confirm nominal and all-three-phase recovery counters, consumer success, and cancellation results; these assertions did not rely on the summary's claims.

- Final unittest log: **31 tests run, 30 passed, 1 skipped** because the OS does not grant symlink creation. New ten review regression tests passed. No actual OS symlink creation/rejection execution is established by the skipped test.
- Logs 02–10: fixture validation; README-equivalent six-job execution/status/export/consumer; idempotent resubmit and repeat with counters unchanged at generation/storage/image_host **6/6/6**; real mode explicitly exits 2.
- Logs 11–31: generation, storage and image_host each undergo lost-receipt unknown, no-op repeated worker, reconciliation, completion, export and verification. Every recovered run finishes with **6/6/6**, not an extra dispatch. Each intermediate repeated unknown has exactly unchanged counters.
- Logs 32–41: cancel-before produces zero dispatches; cancellation after unknown preserves unknown through reconcile, holds generation intents at one, and both cancelled exports exit 2.
- Independently recomputed and matched **118** attempt-03 preserved file hashes in `PRESERVATION-FINAL.json`.
- Separately executed only the read-only consumer with `.venv\\Scripts\\python.exe -B -X utf8` against the four final retained exports. All returned valid, six jobs, authentication not provided. No service state, tests, bytecode or source files were written by these checks.

Evidence hash anchors:

```text
2d5a2270d563239175d35e28525f9051c2bf868c99c529830687307a1afbbbb9  evidence-final/commands.json
2263d82dc92c98548e0e7af7857d72a1851e25f2c5cb6a83a139ab51927b0565  evidence-final/summary.json
019f2b5d9c7b219bdf3d8314b012b5c9c17f1b6737dce39f81f5515153c482ad  PRESERVATION-FINAL.json
```

Export result digests independently verified:

```text
3435165374d3585d9737d6887d50364882b13ff1b911c5b06b0c5f44bbd674e7  readme-export
ed979f8b6f74ad9be53fc5eafeed4d98aaed9aa50b115a0ab3ffde3c25484ae9  recovered-generation-export
0c84998390ad7bb72e4d9744953750cab324be11fa918e9285f695e2b21db4a1  recovered-storage-export
a0d12b914ea999fd2c6e80d62324c3c1fd5634777c7d2c02e808568f72156638  recovered-image_host-export
```

### Scope gates remain explicit

Actual source contains **no catalog/selection bridge**: CLI takes local package paths, service imports only local helpers and standard-library facilities, and `make_fixture.py` produces synthetic data. Selection snapshot identifiers/hashes are frozen assertions supplied in that package, not independently retrieved catalog truth. Integration/producer authenticity therefore remains absent, not silently completed.

Trusted single-user operation is not tenant authorization: task IDs and manifest tenant strings provide identity/idempotency binding, not access control. Real adapters, model quality, remote receipts/authentication, remote cancel/refund, full JCS, non-PNG formats, hostile concurrent path swaps, automatic stale-lock recovery and actual hard-kill/power-loss proof remain outside this pass. Missing-receipt pre-call restart evidence is strongest for generation, while source applies the same unknown-intent stop mechanism to all three phases. FakeStorage's separate object copy is not re-queried for remote durability. Broad receipt-schema strictness and polished malformed-package CLI errors remain hardening opportunities, not verified production properties.

The earlier attempt-04 `evidence/` is superseded by `evidence-final/` for this verdict. Original initial/follow-up findings above are retained unaltered. Only REVIEW.md was modified by this reviewer.
