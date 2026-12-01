# Independent read-only review — attempt 06

Reviewer child agent: `41cf98d5-f212-4aea-9541-08c7d52726d1`.

This file records the child's returned findings/attestation; the parent wrote the report artifact. The reviewer did not edit source or evidence. The reviewer inspected the available skill catalog first; no listed browser/frontend/ACL-diagnostic skill matched ordinary read-only Python/PostgreSQL review.

## Hash binding and method

- Initial manifest: `SOURCE_SHA256.initial.txt`, SHA256 `f2072a3170f4f6bf47f4138475d10eec26bd3c286cab29441018d87866057431`.
- Final manifest: `SOURCE_SHA256.txt`, SHA256 **`1490f92bf2cb0c4416cf01c5cf952880918014ae0e3ebba45f2ec48f75579b19`**.
- Reviewer independently recomputed the manifest and **all 11 listed source/test hashes** on both passes. All entries matched on final rereview. The initial attestation was explicitly not applied to later-edited source.
- Directly inspected full catalog importer/runtime/PG store/live harness and four catalog test modules, pure normalization, relevant legacy imports, and the established bounded engine constructor.
- Directly inspected original initdb and focused/full-regression evidence. UTF-16 PowerShell logs required read-only decoding after the read tool rejected their encoding. Reviewer did not accept parent narration as evidence.
- No writes, services, bootstrap retries, network, installs, secret reads or Git operations were performed by the reviewer. Reviewer disclosed that some read-only PowerShell calls inadvertently included same-mode workspace-write metadata; no wider access or filesystem modifications occurred. This procedural defect is not represented as omission compliance.

## Initial findings and remediation

### M1 — accepted oversized product identity could exceed PG B-tree limits

Initial source allowed a numeric ID up to the general 65,536-byte field limit, while both PG indexes include the full ID. A high-entropy 10,000-digit ID could be accepted by preview but cause a whole PG transaction to fail on index-tuple size.

**Fixed and independently accepted:**
- `catalog_import.py` now caps canonical numeric IDs at 256 ASCII bytes before row acceptance.
- Invalid row preserves its raw identity/evidence and becomes rejected; valid neighboring rows remain accepted.
- Normalizer version changed to `legacy-source-v2-id-bound`.
- `catalog_pg.py` shares the same bound and rejects oversized query IDs before database access.
- Added mixed valid/10,000-digit input, raw preservation, 256/257 boundary, and no-query-connection regressions.

### M2 — schema exclusion wildcard could hide a user schema

Initial SQL `NOT LIKE 'pg_%'` treated `_` as a wildcard and could skip a legitimate user schema such as `pgcustom`, incorrectly allowing initialization in a nonempty database.

**Fixed and independently accepted:**
- Exact `pg_` reserved-prefix comparison replaces the wildcard predicate.
- Regression asserts the actual predicate and refuses `pgcustom` without CREATE/create_all.

### Additional inspected correction

The parent changed the server-address SQL to `host(inet_server_addr())` to avoid inet-mask text representation ambiguity. Reviewer inspected the expression, exact loopback comparison, retained identity checks, and matching regression assertion.

## Final reviewer attestation (returned assessment)

> Independently re-read regenerated SOURCE_SHA256.txt and computed SHA256 for manifest plus all 11 listed files. All 11 exactly match. Verified manifest SHA256: 1490f92bf2cb0c4416cf01c5cf952880918014ae0e3ebba45f2ec48f75579b19.
>
> Both prior MEDIUM findings are resolved in reviewed source. No unresolved critical/high/medium findings identified within reviewed scope.
>
> Preview path remains standard-library/pure normalization only. Explicit configuration is lazy and fixed-target; no auto dotenv. Initialization is explicit and transactional; commit does no DDL. Snapshot persistence uses scoped uniqueness and one READ COMMITTED transaction, with row chunks in the same transaction and original evidence checks. Product output remains accepted observation history, not active products or generation/tasks/projections.
>
> Directly read review-fix-focused-tests.log: 35 tests in 0.342s, OK. Did not run tests or await/poll final full regression. Runtime blocker remains the inspected initdb restricted-token87/reexec3/admin bootstrap refusal: real PG checks0, live acceptance NOT PASSED. Unit/mocked contracts cannot prove real PG concurrency/rollback/start-stop lifecycle.
>
> Source fixes accepted at the final manifest, conditional on separately documenting the unresolved live-runtime validation gate; this is not a live-PG acceptance approval.

## Test provenance and remaining gate

The parent subsequently collected final full regression: **557 tests / 102.724s / OK / exit0**, `review-fix-full-regression.log`. This is parent-collected test evidence, not a claim that the reviewer reran the suite. Source remained bound to the final verified manifest.

There is **no real PG transaction/concurrency/rollback/start-stop acceptance** in this attempt. The native runtime could not bootstrap. The live harness is opt-in code with mocked safety tests; its late-start/shutdown-failure paths are not proven by a real run. Synthetic trust authentication and task-owner privileges are not production security approval. Raw dianleida mapping and active product/Web projection remain out of scope for this review acceptance.
