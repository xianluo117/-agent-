# attempt29-review01 addendum — R29-2 correction

## Scope

This is an evidence addendum to the sealed `attempt29-review01`. It does not edit or silently revise the original REPORT/findings, and it does not re-review attempt30 or any new candidate. The original attempt29 parser and test bytes were re-verified by exact hash before the two requested short-source checks.

Catalog check: browser, frontend design and ACL diagnosis do not apply; no skill/MCP invoked. No C/env/DB/auth/dependency/git/model operation, source/candidate/old-review edit or configuration change. No background jobs.

## R29-2 status: CLOSED as a current attempt29 defect

The prior review's R29-2 wording that the sealed current implementation produced empty type-only observations was incorrect. The prior turn's `targeted-results.json` already showed both cases with `PARSED`, `status=UNKNOWN`, `paths=[]` and an `images` literalObservation. The sealed attempt29 parser was rechecked directly now, using exactly the requested files:

- `scripts/literal-observation.mjs`: SHA256 `a3a18b0c2ece6648a5b968f2cbc09c33750a4fb3da240093d4e7200667cac69b`, 5090 bytes.
- `tests/literal-observation.test.mjs`: SHA256 `92b03ad46ae8d9ef999df09de24739bd41293ee24564ce1300fe7bdeb9bfc3f3`, 4400 bytes.

Actual real-TypeScript-parser outputs:

1. `import type path from "node:path"; export const paths={images:"images"};`
2. `import "node:path"; export const paths={images:"images"};`

Both returned:

```json
{
  "status":"UNKNOWN",
  "parseStatus":"PARSED",
  "paths":[],
  "literalObservations":[{"exportName":"paths","field":"images","line":1,"literal":"images","evidence":"SYNTAX_LITERAL_ONLY_NO_BINDING_OR_RUNTIME_INFERENCE"}],
  "dataDir":"UNKNOWN",
  "activeRuntimeReference":"UNKNOWN"
}
```

This is consistent with the pure syntax-observation contract: no binding or runtime inference, no path success. The sealed run02 failure belongs to an earlier test/parser state where the observation root had not yet been visited, as the author report says; it is not evidence of a current sealed attempt29 failure. Therefore this addendum **closes R29-2 as a current implementation finding**, while preserving the original finding/history in the old review files unchanged.

## R29-4 clarification

R29-4 remains open, but it is a policy/robustness finding, not a claim that a read-only `closeSync` error leaks business data or creates a path fact. The current `finally { try { closeSync(fd); } catch {} }` silently converts a close failure into an otherwise successful observation. The required repair is to define and test a fixed close-error policy—preferably structured UNKNOWN/CONFIG_READ_FAILED with exit2, or explicitly documented safe ignore semantics. No content, secret or runtime-path leak was observed or asserted by this addendum.

## Remaining original findings

R29-1, R29-3, R29-4 and R29-5 remain REQUEST_CHANGES exactly as previously recorded:

- R29-1: missing/undefined initializer can throw TypeError.
- R29-3: no-O_NOFOLLOW fallback does not explicitly validate opened regular/non-symlink type.
- R29-4: close-error policy is silently swallowed and untested.
- R29-5: arbitrary short caller fileName is echoed.

No conclusion here changes the prior runtime limits: active DB, DATA_DIR, capacity and C behavior remain UNKNOWN/NOT_VALIDATED. No target configuration is executed and no env is read.

## STOP

This addendum corrects only the R29-2 status and clarifies R29-4. The original sealed review remains immutable. New candidate review is out of scope. No deployment, C operation, or model/fallback change occurred. STOP.
