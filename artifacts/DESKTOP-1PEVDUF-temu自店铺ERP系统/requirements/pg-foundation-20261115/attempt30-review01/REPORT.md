# attempt30-review01 — independent review

## Verdict: STATIC_ACCEPT (scoped offline literal-observation utility)

The four carried findings R29-1/3/4/5 are closed at static/mock scope. R29-2 remains closed by the prior addendum and is not reopened. This verdict does not certify Linux filesystem behavior, C/runtime DATA_DIR, active DB, capacity, backup consistency, SSH/authentication or production operation.

## Scope and boundaries

Catalog checked first: browser, frontend design and Windows ACL diagnosis do not match this offline parser review; no skill/MCP was invoked. No AGENTS.md was found in workspace/checked ancestors. Writer turn25 exit0/stop is user-supplied history, not independently process-verified. The previous tool handle was aborted before dispatch and is not treated as a test result.

Read the actual attempt30 script, complete 42-case test file, fixture, report, scope/preservation evidence and 50-entry manifest. No author/old sealed/source modifications, C/SSH/auth/agent/key/ACL/account tools, DB/env reads, install/dependency/git/model operations or network research. Only the new review directory is written. No background jobs.

## R29-1 closed — absent initializer safety

`literal-observation.mjs:23-25` checks `declaration.initializer` before object-literal inspection. `export declare const config: any;`, non-object initializers and unsupported declarations produce no observation and do not throw. The sealed test has `syntax.noInitializer` and `syntax.nonObject`; independent 42-case run passed. This is syntax observation only, not a TypeScript value/binding result.

## R29-3 closed — fixed entry, fd type/race checks and bounded IO

`readFixedConfig:40-54` uses fixed package-root `apps/server/src/config.ts`, lstat regular/non-symlink and pre-open size limit. Missing O_NOFOLLOW is an explicit `PLATFORM_UNSUPPORTED` refusal before open/read, which is honest on Windows and must not be weakened to a successful read. After open, fstat requires regular/non-symlink and same identity; final fstat repeats regular/non-symlink and identity checks including dev, inode, size, mtime, mode and file-type predicates. The buffer is MAX_SOURCE+1 and readSync stops at EOF or the bound; growth above the bound returns SOURCE_LIMIT. finally closes the fd.

The sealed test covers no-O_NOFOLLOW/no-open, oversized pre-stat/no-open, opened type/symlink/identity, final type/symlink/identity, open/fstat/read/final-fstat errors, normal EOF, MAX+1 growth and close execution. Independent run passed all named cases. This proves only the mocked control flow; it is not a real Linux race or filesystem guarantee. Windows CLI exit2 with JSON `status=UNKNOWN`, `reason=PLATFORM_UNSUPPORTED`, empty paths is correct refusal, not a defect and not evidence of reading real config.

## R29-4 closed — close-error policy

`readFixedConfig:41,52-54` stores result/exit and performs close in finally without returning from finally. A close exception replaces the result with fixed `CLOSE_FAILED`, UNKNOWN and exit2, including when a prior read failure exists. The sealed tests explicitly cover `closeThrow`, close overriding an earlier read error and growth plus close failure; all passed. This policy does not claim that a read-only close failure leaks business data or creates a path fact; it is a deterministic IO-failure policy.

## R29-5 closed — filename does not echo

`parseSourceObservations:13-17,34` ignores the caller hint for output and returns fixed `file: CONFIG_SOURCE`. `readFixedConfig` also emits only the fixed label. The test passes `SECRET_FILENAME` and asserts the serialized result does not include `SECRET`; independent 42-case run passed. Source literals, error messages and target contents are not emitted by this utility.

## R29-2 retained prior closure

The previous addendum independently established that type-only and side-effect imports produce `status=UNKNOWN`, `paths=[]` and syntax-only literal observations. Attempt30 keeps that contract and tests both. This review does not alter the original review01 or addendum records.

## Test and integrity results

Independent normal Node run, without target configuration execution:

- `tests/literal-observation.test.mjs`: **42 named cases PASS**, including 20 syntax cases, parse/source/node/observation/depth limits and 17 IO cases.
- Windows CLI: **exit2**, valid JSON, `reason=PLATFORM_UNSUPPORTED`, `paths=[]`; explicit expected refusal because O_NOFOLLOW is unavailable. No real config read was accepted.
- `node --check`: exit0.
- Candidate manifest: **50/50** entries exact hash/bytes; manifest **24821 bytes**, SHA256 `98e306d7ac458650f2f0a900f0c07556a8f60d621321559b69fb1607e3dc00aa`.
- `literal-observation.mjs`: **5076 bytes**, SHA256 `3fd6e8ddd43f5ee10b6a92e97a2ec3915d08d338237465dbcbf0bfb4c86a7c07`.
- Test file: **5958 bytes**, SHA256 `bf1eab0c5349c187493bb091111bc18a0b9c7a5ecb9e1467c49bb7550a3bb2ff`.
- Candidate REPORT: **5253 bytes**, SHA256 `50b8f8be57f9f9eb434750f84145aa8e8a798d286b15cf3481afda276e3f5f00`.
- `preservation-before.json`: **256/256** entries exact hash/bytes; source baseline **50/50** exact hash/bytes. This validates the supplied inventories against current files, not their historical creation timing.

The 42-case count is named test cases, not a claim of 42 independent Linux/runtime scenarios. Mock success is not Linux FS, C, active-DB, backup, capacity or business acceptance. The candidate does not implement capacity collection. User-reported remote DB stopped-writing status remains unverified and does not imply all workers/timers/WAL are stopped.

## Next boundary

No more TypeScript framework work is required by this scoped review. Any next business step is lead-planned exact runtime evidence: confirm actual DATA_DIR and exact main DB/WAL/SHM paths plus bounded resource/space metadata. That requires separate authorization and is outside this parser review. No C, env, DB or production access occurred here.

## STOP

STATIC_ACCEPT is limited to the sealed offline syntax-observation implementation and its mocked IO contract. Candidate and prior sealed bundles remain unchanged. Review output is public-only, destination unassigned, no transfer, no active jobs. STOP.
