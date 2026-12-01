# attempt14-review02 — independent read-only R01/R02 review

## Decision
**R01 CLOSED (static acceptance); R02 CLOSED (static acceptance). No remaining confirmed implementation bug found within this repair scope. Overall runtime acceptance remains NOT_ACCEPTED.** This is not PG, HTTP, browser, bundle or deployment PASS. The Linux A-intermediary option is explicitly NOT_APPROVED and excluded from acceptance.

- Task: pgexec-20261116-q2; requirement: pg-foundation-20261115.
- Reviewer: session-547f99ed-59d8-4763-bdc1-ba4feb847564.
- cwd: D:\Code\temuproductanlay-pg-foundation-20261115.
- branch: req/pg-foundation-20261115.
- HEAD: dd1ca17d55643718161143865fdda061a3645a30, baseline only, not an implementation commit.
- Implementation writer stopped by human handoff. No subagents. No source/dependency/preset/policy changes. No tests/typecheck/build/PG/service/browser/Linux accesses executed by this reviewer.

## Conventions and evidence integrity
Checked AGENTS discovery and relevant root/ancestor/app/artifact locations; no applicable AGENTS.md found. Reviewed session skill catalog and local .roo/skills directory. Previously loaded local modal instructions remain available; this change contains no confirmation modal, browser action or unexpected ACL denial. No catalog skill matches this read-only source review, so no inapplicable skill was invoked. Existing README conventions retained.
Read attempt14 repair report, Linux plan, three implementation delta files and all three support scripts in full, plus direct/typecheck logs. Earlier review01 supplies unchanged backend context; hashes independently prove the backend, shared contract, routing and original39 were not changed.

Manifest SHA256 independently matched:
`2a3a724e485bc00409acea22da741ad56bfc8b7650d7babbc51643995d6d07e1`.
Programmatic validation:
- Actual tracked-diff plus apps/packages untracked implementation path set equals manifest: 50 files.
- Actual added/changed hashes against attempt13 manifest equal delta set: 3 files (API, page, new state module).
- Original39 hashes unchanged, including migrations 0001–0006.
- Every files/delta/support/tests record hash and bytes matches current disk: 50/3/3/2.
- Both direct/typecheck before-after bindings are equal and contain exactly 53 paths (50 implementation + 3 support), all matching current hashes. Both exit files contain 0 and agree with manifest.
- Independent memory-only raw reconstruction: git diff --binary HEAD followed by Ordinal-sorted apps/packages untracked git diff --no-index --binary -- /dev/null path. Expected no-index exit1 accepted as diff, not test failure.
- Reconstructed fullDiff: `dbf2a50940848a9e72a32abcae34e223cff552c78e07061dde9d8129cdf6c88f`.
- Final per-file/support/test hash and bytes seal equals beginning binding; manifest hash unchanged. No observed source drift. No new source copies, patches or verification scripts written.

## R01: actual React/store wiring accepted statically
Locations: `apps/web/src/pages/PgInventoryReviewPage.tsx:9–13,17–29`; `apps/web/src/pages/pg-inventory-review-state.ts:9–45`.

The component creates one model per mounted page using a useState initializer, subscribes to its actual getSnapshot/subscribe via useSyncExternalStore, and calls start/stop from the effect. This is the same pure model imported by the controlled tests, not an unused test-only abstraction. Creating the model has no network side effect. Snapshot object identity stays stable until an update; subscribe provides unsubscribe.

List/product resources now own loading/error/data/key independently. reviewBusy uses logical OR. Cards use their own loading flags, and separate Alerts expose list/product errors. Selection/cursor/limit actions touch only products; a list failure survives product actions. Refresh intentionally retries both and resets each request's own error, which is appropriate.

Each load owns an AbortController ticket; success, catch and finally all check active, current ticket identity, non-aborted signal and matching resource key. Product key includes org/batch/cursor/limit. select/setCursor/setLimit synchronously call products(), cancel the previous ticket and replace data with null before returning, rather than waiting for React effect cleanup. Promise scheduling also checks current before calling the fetcher. Even a transport ignoring abort cannot commit stale data/error/finally after a subsequent action.

stop invalidates both tickets and active state, preventing late notifications. It deliberately retains the private snapshot's loading fields while stopped; this does not leave the mounted UI stuck: a real unmount discards that model, and effect replay start reloads/replaces both resources with fresh tickets. Old tickets cannot revive when active becomes true again. The actual JSX does not render a second independent result cache, so selected heading and displayed detail are not split between unrelated React state setters.

No remaining R01 bug identified. Browser lifecycle/render scheduling and real transport behavior remain unverified; controlled model tests are not mounted React tests.

## R02: budget recovery accepted statically
Locations: `apps/web/src/pages/PgInventoryReviewPage.tsx:25–28,32–37`; `apps/web/src/pages/pg-inventory-review-state.ts:42–44`; `apps/web/src/api/pg-inventory-review.ts:9`.

Selected published batches always expose a 1..50 product page-size Select outside the data-dependent tree. PAGE_BUDGET_EXCEEDED at limit>1 exposes an explicit reduce-to-1/reset-first-page button. Model setLimit validates range/integer, sets cursor=null, cancels old request and starts a fresh product request. API serializes selected limit rather than hardcoding20. New response nextCursor drives the next page; old-limit cursor is not reused.

On errors products.data is null, so the UI does not label failure as an empty successful page. At limit1 a budget failure remains explicit and does not automatically retry. The page renders all returned colors/cells/relations and quantity strings without slicing or Number conversion. Server subtree/byte budget enforcement is unchanged. Disabling controls while either request is pending is intentional and bounded by existing request completion behavior, not the old premature busy-clear bug.

No remaining R02 bug identified. Actual 20-product SQL/byte-budget trigger and complete PG pagination remain unverified.

## Controlled tests: evidence and limits
`scripts/attempt14-direct.mjs:9–21` and hash-bound log record 15 passing groups: 2 completion orders × 4 failure patterns; list error persistence; rapid product selection/cursor changes with late success/failure/finally; stop and restart; budget recovery with limit reset; single-product budget failure; API URL serialization. These tests deliberately use promises that can settle after abort, providing useful coverage beyond relying on native fetch cancellation.

Limitations:
- Tests call the model directly, not mount PgInventoryReviewPage or exercise AntD controls/useSyncExternalStore under a real renderer. Actual component wiring was inspected statically.
- Budget failures are manually rejected with PAGE_BUDGET_EXCEEDED; they do not construct 20 real PG products that trigger server budgets. The complete() fixture is partial DTO-shaped JavaScript data. Deep equality shows the model does not mutate/truncate that fixture, not full schema compliance or real database completeness.
- Restart test models stop/start, not actual browser StrictMode execution. Controlled microtask flushes are not a network/browser scheduler proof.
- API test stubs global fetch and inspects URL query parameters. It does not prove cookie/session authentication, HTTP response handling under a real proxy, or real fetch abort semantics.
- Historical attempt14 typecheck exit0 is static shared/server/web evidence only; no independent rerun. Historical build remains unverified after esbuild EPERM. No build/Vitest fork/initdb/symlink retry.
- Actual PG permissions/view-owner semantics, SQL execution, RR/concurrency/faults, real HTTP login and browser integration remain NOT_VALIDATED. Earlier attempt13 direct middleware injection is still not real HTTP login.

## Linux boundary — expressly excluded / NOT_APPROVED
`reports/attempt14-linux-readonly-plan.md:20–21` proposes A as an intermediary if B lacks independent SSH identity. That option conflicts with the stated A boundary. It is NOT approved, is not a fallback authorization, and must not be used for A-intermediary business reads or represented as accepted by this review. This review's explicit exclusion supersedes any inference of approval from that plan or its presence in an implementation allowlist. Do not edit historical evidence merely to conceal that proposal; a future plan must remove/supersede it before approval.

C remains pending **B independent authentication or a confirmed already-installed C Harness**, with explicit access authorization and trust prerequisites. A's access does not establish B authorization; dsh absent from PATH does not prove it is uninstalled or authorize searching/installing it. No key/agent transfer, remote business reads, SSH, installation, account/authorized_keys/PATH/policy changes were performed. This planning exclusion does not reopen the resolved local UI findings and does not grant any Linux execution approval.

## Seal / handoff
Review outputs only: this Markdown, evidence/attempt14-review02.json, and exact evidence/attempt14-review02-mirror-allowlist.json. The allowlist contains only this sanitized report and JSON, with SHA256/bytes; no source, patch, raw, database, env, credentials or Linux plan is added. No mirror transfer executed. Final artifact metadata is returned separately to avoid self-hash recursion. Stop writing after sealing; no commit/push/merge/deploy.
