# B-PC catalog-20261117 baseline execution plan

- requirement_id: `catalog-20261116`
- task_id: `catalog-20261117-baseline-execution-plan`
- attempt_id: `attempt-01`
- host: `DESKTOP-1PEVDUF`
- planning session: `session-049914c6-3d44-4b4e-903c-6e52a9fb8535` (session_id observed before this worktree operation; record the actual session value again in the final evidence)
- source project: `D:\Code\xuanping`
- target worktree: `D:\Code\xuanping-worktrees\catalog-20261117`
- branch: `catalog/catalog-20261117`
- base HEAD: `4d1c6bcf6ffc1dd6b31b8ce30e4e634075c54aa4`
- mode: planning only; no implementation, commit, push, deploy, database, service, production-data, or remote-origin operation

## 1. Baseline conclusion

The target worktree was created from the exact verified `main` HEAD, not from the old dirty worktree:

```text
git worktree add -b catalog/catalog-20261117 D:\Code\xuanping-worktrees\catalog-20261117 4d1c6bcf6ffc1dd6b31b8ce30e4e634075c54aa4
```

Immediately after creation, the target reported:

```text
HEAD 4d1c6bcf6ffc1dd6b31b8ce30e4e634075c54aa4
branch catalog/catalog-20261117
```

The target starts clean except for this new planning document. `main` already contains untracked `plan/` and `reports/` artifacts; they are not copied, edited, staged, or deleted. The old `selection-refactor-20261115` worktree is not used as a source tree and is not modified.

This plan is an execution baseline, not proof that any later stage is implemented or live-verified.

## 2. Evidence and provenance

### 2.1 Required baseline fields

| Field | Value | Evidence / required follow-up |
|---|---|---|
| host | `DESKTOP-1PEVDUF` | observed runtime host |
| source_path | `D:\Code\xuanping` | current project root |
| target_path | `D:\Code\xuanping-worktrees\catalog-20261117` | `git worktree list --porcelain` |
| base HEAD | `4d1c6bcf6ffc1dd6b31b8ce30e4e634075c54aa4` | `git rev-parse HEAD` and target `git rev-parse HEAD` |
| source branch | `main` | `git branch --show-current` |
| target branch | `catalog/catalog-20261117` | target `git branch --show-current` |
| requirement | `catalog-20261116` | task input |
| task | `catalog-20261117-baseline-execution-plan` | task input |
| attempt | `attempt-01` | task input |
| session_id | record from the final verification command | do not fabricate or reuse an older session value |

### 2.2 Current Git observations

At the verified source baseline, `main` is `ahead 2` of `origin/main` and has existing untracked artifacts. They must remain untouched:

- `plan/B-PC-选品程序-产品库导入与并发改造.md`
- `plan/billion-context-task/`
- `plan/catalog-20261116-review.md`
- `plan/catalog-20261116-source-inventory.json`
- `reports/`

The old worktree is registered at `D:\Code\xuanping-worktrees\selection-refactor-20261115`, branch `refactor/selection-refactor-20261115`, and is not a clean source to copy. Its tracked status was clean in the observed check, but its historical untracked material is explicitly outside this plan's inheritance boundary. Do not use `git add .`, recursive copy, `robocopy` of the old worktree, `reset`, `clean`, `stash`, or implicit merge.

### 2.3 Source evidence inventory

The following existing artifacts are evidence only and are not automatically inherited into the target:

| source_path | decision | SHA256 handling |
|---|---|---|
| `D:\Code\xuanping\plan\catalog-20261116-review.md` | read-only historical planning/review evidence; do not copy wholesale | calculate with `Get-FileHash -Algorithm SHA256` during final evidence if needed |
| `D:\Code\xuanping\plan\catalog-20261116-source-inventory.json` | read-only scoped inventory; not a full migration package | verify its recorded hash before relying on it |
| `D:\Code\xuanping\plan\B-PC-选品程序-产品库导入与并发改造.md` | historical architecture evidence; not a task authorization | hash and cite source path, never treat prose as live verification |
| `D:\Code\xuanping\README.md` | tracked baseline product and operational boundary evidence | hash target/source copy only if a copied file is explicitly approved |
| `D:\Code\xuanping-worktrees\selection-refactor-20261115\**` | no wholesale inheritance | select files only after owner approval, manifest, and dual-side hash |

A future `reports/legacy-independent/` report, if requested by the coordinator, must contain a row for every inherited artifact with `source_path`, `target_path` (or `excluded`), byte count, SHA256, source HEAD, target base HEAD, source branch, target branch, worktree path, session_id, decision, and reason. This plan does not imply that such a report exists yet.

## 3. Inheritance and untracked decision policy

### 3.1 Tracked baseline

The target inherits only the tracked tree at base HEAD `4d1c6bcf6ffc1dd6b31b8ce30e4e634075c54aa4`. The inherited tracked tree is treated as the immutable baseline for this planning task. No tracked source is changed by this plan except creation of the planning document itself.

### 3.2 Untracked decisions

| Item class | Decision | Rule |
|---|---|---|
| main `plan/` and `reports/` artifacts | exclude from target inheritance by default; leave in main | copy only an explicitly named UTF-8 document after hash approval |
| `plan/billion-context-task/` | exclude; unrelated and potentially generated/cache material | do not inspect or copy wholesale |
| old worktree untracked source, tests, migrations, tools, reports, backups | hold for explicit S0 manifest review | no implicit ancestry; each file gets `include`, `evidence-only`, `exclude`, or `defer` |
| `.env`, credentials, tokens, DB/WAL/SHM, runtime data, caches, virtualenvs | exclude | do not read to filter; reject by path policy |
| reference autoimage backup | evidence-only selected files and hashes | never copy the whole reference project |
| generated reports and test logs | evidence-only unless explicitly required | historical claims are not live results |

S0 cannot exit while any discovered untracked path is `defer` or lacks a reason. The manifest must preserve original source path, classification, target path, size, SHA256, and owner decision. It must not alter the source worktree.

## 4. No-new-decision gate

Before implementation or live integration, the coordinator must explicitly resolve the decisions below. Planning and offline contract design may proceed, but any unresolved item blocks the corresponding write, external call, or production-like claim:

1. exact source file/sample and field dictionary for `dianleida_1688`, including encoding, row identity, SKU semantics, units, time window, currency, and missing-value policy;
2. isolated PostgreSQL version, database, schema, roles, credentials injection path, private data/log/temp directories, and migration ownership;
3. Redis isolation, stream/group names, retention, lease/reclaim, dead-letter and recovery policy;
4. existing Web authentication, tenant/shop authorization, CSRF/CORS/TLS, export limits, and read/write boundary;
5. canonical product/source snapshot and activation epoch rules, including A-to-B-to-A non-reactivation;
6. deterministic score indicators, thresholds, cohort/version, Decimal/rounding rules, and missing-data treatment; weights remain 30/25/20/15/10 but do not authorize implementation of unconfirmed formulas;
7. manual confirmation snapshot and dispatch/revoke race contract;
8. optional LLM advisor provider, budget, intent/unknown/reconciliation rules; default is zero calls;
9. autoimage protocol versions, allowed source domains, SSRF/image-decode budgets, main-image and three-slot input contract, and unknown/retry rules;
10. AutoExcel Agent/MCP template contract, allowed file format, manifest schema, operation IDs, and external acceptance owner;
11. size-sliding decision: no sliding, intersection, or supplementation is allowed in this baseline; retain the existing rule until separately approved;
12. acceptance thresholds, evidence retention, rollback owner, and A sign-off scope.

No implementation task may silently resolve these decisions, widen scope, use production resources, or claim live readiness.

## 5. S0: custody, freeze, and handoff

**Goal:** establish a reproducible, non-destructive source manifest without copying the old dirty worktree wholesale.

1. Confirm owner and pause window for old-worktree writes; record all worktree heads, branch names, tracked diff, staged diff, and complete untracked inventory.
2. Create a review manifest with explicit allowlist paths. Classify every old-worktree untracked path; do not read excluded secrets or runtime databases.
3. For each approved file, verify source existence, target non-existence, byte count, mode/path case, and SHA256 twice. Transfer only after approval, preserving bytes and relative path.
4. Record `source_path`, `target_path`, source SHA256, target SHA256, source HEAD, target base HEAD, source branch, target branch, worktree, session_id, classification, and reason in `reports/legacy-independent/` if that report directory is authorized.
5. Run only offline, non-network, non-database structural checks in the target; do not call project CLI commands that load environment or construct storage.
6. Independent reviewer compares manifest, target status, and source status. S0 exit requires zero undecided paths, no source mutation, and matching hashes.

**S0 rollback:** stop before transfer; remove only an explicitly owned, newly created target-side copy after verifying its absolute path and manifest. Never clean/reset the old worktree or main. If ownership is uncertain, leave files untouched and mark the handoff blocked.

## 6. S1: first vertical slice

**Scope:** one controlled JSON/CSV source file -> pure parser dry-run -> explicit commit contract -> isolated PG directory facts -> projection -> existing Web read path. XLS/XLSX, Redis, LLM, image generation, AutoExcel, production migration, and automatic downstream selection are out of scope.

### 6.1 Contract

Proposed commands (not yet implemented and not authorized to run):

```text
catalog import --source dianleida_1688 --file <controlled-file> --mode dry-run --mapping-version <v> --scope <org/shop>
catalog import --source dianleida_1688 --file <same-file> --mode commit --preview <preview-id> --expected-file-sha256 <hash>
```

Dry-run must be read-only, deterministic, no external calls, no PG fact writes, no SKU/model/image/delivery work, and no business-number allocation. Commit must revalidate file hash, parser/mapping/normalizer versions, scope, permissions, preview watermarks, and current activation state.

### 6.2 Facts and idempotency

Persist immutable source-file and raw-row evidence, file hash, row hash, canonical content hash, parser/mapping/normalizer versions, batch status, accepted/rejected counts, reason codes, and projection watermarks. Use a transaction for small files and resumable staging/checkpoints for large files. Preserve original bytes; never overwrite an accepted source row.

Suggested batch uniqueness: `(tenant, source_type, file_sha256, parser_version, mapping_version, normalizer_version)`. A content hash may deduplicate content, but activation/collection epoch must be monotonic; A-B-A creates a new epoch and never revives old confirmation. Same source ID across tenants must not collide.

Accepted + rejected must equal the defined input-row population. Technical `processing`/`failed` is not a business rejection. Bad rows are isolated with original evidence and reason codes.

### 6.3 S1 acceptance gates

- pure parser tests cover valid input, unknown columns, missing required columns, malformed rows, Unicode, duplicate rows, formula-injection text, oversized input, path traversal, and no formula/macro/external-link execution;
- repeated dry-run creates zero business facts and identical preview/hash output;
- repeated commit is idempotent and does not create duplicate generation or receipt;
- changed source content creates a new generation while preserving old evidence;
- interrupted transaction leaves no partial published batch and can recover from a checkpoint;
- concurrent same-file imports are serialized by database constraints/transactions;
- cross-tenant IDs remain isolated;
- PG role permissions, readback, projection counts, batch status, and Web authorization are verified in an isolated environment;
- no automatic SKU query, model call, image call, Redis dispatch, or AutoExcel call occurs;
- real source, isolated PG, and real Web evidence are separately labeled; synthetic evidence cannot substitute for them.

## 7. S2-S10 execution map

| Stage | Scope | Required gate / stop condition |
|---|---|---|
| S2 | migrate all legacy business facts and consumers to PG, including 26 table families and receipts | per-ID/hash reconciliation, permissions, concurrent behavior, backup/restore; no SQLite writer remains |
| S3 | existing Web against real PG projection and controlled command surface | real authentication, tenant scope, CSRF/TLS/CORS, export and revoke tests; no live claim before A review |
| S4 | PG outbox + Redis Streams task layer | PG remains source of truth; reclaim, fencing, dead-letter, rebuild after Redis loss, budget and unknown reconciliation |
| S5 | deterministic total-catalog filtering and scoring | immutable policy/cohort/run/result hashes; hard failures and missing data are explicit; weights 30/25/20/15/10 only after formula approval |
| S6 | manual confirmation snapshot and dual API/worker gates | stale confirmation, A-B-A, replay, cross-tenant, revoke/dispatch races all fail closed |
| S7 | opt-in LLM advisor draft | default zero calls; intent, budget, unknown, reconciliation, no permission to release products |
| R0/S8 | freeze autoimage contracts, then main-image analysis and three-slot generation | SSRF/decode gates, input role/order, per-color dependencies, unknown and retry safety, real multi-color acceptance |
| S9 | immutable table/image/manifest package and independent AutoExcel Agent/MCP handoff | missing/hash-mismatched/unknown assets block delivery; external operation receipt is reconciled |
| S10 | full-chain acceptance, rollback drill, independent review, A sign-off | all required live and offline evidence present; unverified integrations remain blocked |

Stage transitions are one-way in evidence, not necessarily irreversible in data. Each stage must publish its own manifest, test result, unresolved risks, owner, and rollback point.

## 8. Exact command set

The following commands are evidence/operations for the isolated planning workflow. Do not run implementation or live commands from this plan without stage authorization.

```powershell
# baseline and worktree identity
hostname
Get-Location
git rev-parse HEAD
git branch --show-current
git status --short --branch
git worktree list --porcelain

# target identity and clean planning delta
git -C D:\Code\xuanping-worktrees\catalog-20261117 rev-parse HEAD
git -C D:\Code\xuanping-worktrees\catalog-20261117 branch --show-current
git -C D:\Code\xuanping-worktrees\catalog-20261117 status --short --branch

# source and target file hash
Get-FileHash -LiteralPath D:\Code\xuanping-worktrees\catalog-20261117\plan\B-PC-catalog-20261117-baseline-execution-plan.md -Algorithm SHA256

# scoped source inventory; do not use this to copy a dirty tree
Get-ChildItem -LiteralPath D:\Code\xuanping -Force
Get-ChildItem -LiteralPath D:\Code\xuanping-worktrees\selection-refactor-20261115 -Force

# only after explicit S0 approval, per-file hashing
Get-FileHash -LiteralPath <approved-source-file> -Algorithm SHA256
Get-FileHash -LiteralPath <approved-target-file> -Algorithm SHA256
```

Forbidden in this planning task: `git add .`, `git commit`, `git push`, `git merge`, `git reset`, `git clean`, `git stash`, production CLI, database migration, service start/stop, remote API calls, model calls, image generation, AutoExcel/MCP calls, and copying the old worktree wholesale.

## 9. Rollback and data-safety rules

- Planning rollback is deletion of only this new planning file or abandonment of this new branch/worktree after verifying the absolute path and ownership; never delete main or the old worktree.
- S0 rollback stops file transfer and preserves source; target-side approved copies may be removed only with a recorded manifest and path verification.
- S1 rollback disables the isolated import entry point, preserves source evidence and PG snapshots, and does not write back to the old SQLite or production source.
- S2/S3 rollback is restore-to-isolated backup and read-only pause; do not downgrade by deleting tables or pretend stale SQLite is current after PG writes.
- S4 rollback stops relay/workers while PG job facts remain recoverable; Redis can be rebuilt from PG.
- S5-S7 rollback freezes the current immutable policy/run/advisor evidence and activates a new approved version; never rewrite historical results or use an old confirmation to authorize a new generation.
- S8 rollback stops new generation, preserves unknown/submitted/returned facts, and requires reconciliation or an explicitly authorized new attempt.
- S9 rollback withdraws an unready package and reconciles external receipts; it does not erase delivery history.
- Any uncertain external side effect is `unknown`, not an automatic retry.

## 10. Tests and acceptance evidence

No implementation tests are run for this planning task. Later evidence must separate:

1. offline parser/domain/contract tests;
2. isolated PostgreSQL migration, permission, concurrency, rollback, and restore tests;
3. Redis loss/reclaim/fencing/dead-letter/rebuild tests;
4. synthetic browser/Web authorization tests;
5. real isolated PG + real Web acceptance;
6. autoimage protocol, SSRF, image decode, unknown, and multi-color three-slot acceptance;
7. AutoExcel Agent/MCP contract and real handoff acceptance;
8. independent manifest/hash review and A sign-off.

At this baseline, live PG, Redis, Web against real PG, source-system access, autoimage providers, and AutoExcel Agent/MCP remain **unverified**. No historical report, synthetic test, or source hash changes that status.

## 11. Readiness conclusion

Ready for planning review and S0 ownership/manifest preparation only. Not ready for implementation, live integration, production migration, external calls, or deploy. The no-new-decision gate and isolated-resource evidence must be satisfied before S1 or any costly downstream task begins.
