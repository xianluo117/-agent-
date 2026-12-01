# Independent review — attempt23-installable-discovery

## Verdict: REQUEST_CHANGES

One confirmed transaction-state blocker, R23-1. R22-1's finite evidence-request deliverable is closed at proposal scope. Candidate tests passing does not establish Linux/C operation or crash durability. No C action or deployment is authorized.

## R23-1 — Medium: pending journal temp is hidden from completion/admission

**Exact code:** scripts/upgrade.py:94-108 (especially105-108),169-188 (173-178,181,188). Related promised behavior: REPORT.md:27,31-37.

stage_state permits and byte-validates journal.next but returns only the canonical journal string. operate therefore cannot see the pending journal transition. tree_state's boolean only represents channel-directory temps, not stage/journal.next. Consequently check can report complete=true/temporaryFiles=false and exit successfully despite a transaction temp and an uncommitted journal transition. Upgrade's committed-state no-op and rolled-back rollback no-op likewise ignore it.

**Reachable interruption:** start COMMITTED with exact NEW wrapper/receipt; approved rollback enters restore, creates/fsyncs journal.next containing ROLLBACK at133, and crashes before os.replace at134. On the next invocation stage_state returns COMMITTED. check reports complete=true, temporaryFiles=false; upgrade returns idempotent success. This conceals the interrupted rollback intent and contradicts the stated rule that temps/partial states require review. Similarly a leftover valid next journal can be ignored in other apparently complete canonical states. This is not a hypothetical foreign-root attacker scenario: the normal journal write-before-replace ordering creates it.

**Independent reproduction:** AST-extracted actual fail/stage_state/operate, fake infrastructure directory/read functions only; files old backups + journal=COMMITTED + journal.next=ROLLBACK; mocked canonical tree NEW/NEW/no-tree-temp. Actual check output was `{"journal":"COMMITTED","wrapper":"NEW","receipt":"NEW","temporaryFiles":false,"complete":true}` (spacing normalized), and upgrade returned no-op. No real OS or updater execution occurred.

**Required fix:** propagate pending-journal-temp presence and, if used for recovery, its validated value into explicit transaction state. A state with journal.next must not report complete or enter an ordinary complete-state no-op. Define one fail-closed recovery policy: either preserve/refuse it for exact root review, or admit only explicitly approved rollback recovery after validating allowed canonical/next journal transitions and the exact tree/backups. Do not infer completion or silently commit a next journal. Add AST/mock tests using the actual stage_state plus operate for the COMMITTED+ROLLBACK-temp interruption, ROLLED_BACK+temp, and the normal temp-free complete states. Keep foreign/truncated temps preserved and no automatic broad cleanup. Submit a new sealed revision; do not edit this bundle.

## Instructions, scope and operations

Skill catalog checked: browser and ACL diagnosis do not apply, so no skill invoked. No workspace AGENTS.md found; D:\AGENTS.md and D:\Code\AGENTS.md absent. Branch observed req/pg-foundation-20261115. Writer turn14 completion/no active writer is requester-supplied, not independently verified process history.

Read full updater logic, all inline wrapper code, old wrapper, old/new receipts, expected authorized_keys, candidate tests, writer report, inline-scope/status and manifest. The long base64 payload assignment exceeds a read-tool display line; all payloads were independently decoded locally via AST literal extraction and matched byte-for-byte to the separately fully inspected payload files. No arbitrary encoded code was executed. Only REPORT.md, findings.json and mirror-allowlist.json are written under this review directory.

No C/SSH/auth/key/agent/ACL/account-tool/deploy/web/production reads, source or sealed-bundle modifications, delegations or background jobs. Local AST/mock execution and bounded public infrastructure reads only. The updater was not imported or run as a real updater.

## Other reviewed controls

### Payloads, receipts and root/app separation

upgrade inputs73-81 decodes pinned public payloads with byte length and SHA256 checks. It does not load caller-supplied deployment files or application modules. read_file42-54 is bounded16KiB, nofollow, root:root exact-mode regular/single-link and stat/fstat identity checked. Only fixed infrastructure paths under TREE/STAGE and account metadata are read by root; no discovery/project reads are called by the updater. Account checks83-92 verify exact name/UID/GID/home/shell/gecos, reverse UID/GID lookup, no members/supplementary-group drift and locked shadow password; missing spwd fails closed and values are not emitted. No account tools or mutation of account databases.

Independently executed only the earlier sealed AST-extracted pure build() against its local public inputs to derive the old receipt and authorized_keys. Both match candidate files exactly. New receipt independently reconstructed by changing revision to23 and wrapper hash/length; exact serialized bytes match. These expected bytes are not observations of actual C receipt. Explicit old digest gate204-210 and exact current bytes prevent arbitrary digest adoption; root's separately approved current-receipt confirmation remains required. Tokens211-213 are approval acknowledgements, not authorization by themselves.

### Ancestors, locks, stage and temps

Root EUID/EGID0 and real root:root non-group/other-writable/non-setgid ancestors215 are required. The nonblocking exclusive flock uses the stable existing /var/lib inode218-226 and closes it in finally; it coordinates cooperating prior provision calls, not unrelated root mutators or existing sessions. Root must exclude such concurrency as disclosed.

Fixed stage must be0700; backups/journal0600, exact names/bytes and no foreign extras. Tree0755/.ssh0755, wrapper0755, receipt0600, key0644 are checked, with fixed one-level directory inventories, not recursive production scanning. Canonical old/new bytes and exact known channel temps are validated before replacement; unknown/truncated temp/stage data refuses and preserves. New files use O_EXCL/O_NOFOLLOW, verify new inode ownership/type/link, exact fchmod, flush/fsync and parent fsync. Atomic replacement applies per file, not to the pair. Root-concurrency assumptions remain necessary for path-based operations.

prepare creates durable exact backup content and PREPARED before tree changes. Preparation failure preserves stage and old tree; no automatic adoption. Ordinary rollback requires exact committed new state; explicit recover-partial admits PREPARED/ROLLBACK. Caught post-prepare failure attempts restore without masking the primary exception; secondary failure is fixed-text. R23-1 is the specific missing stage-temp admission signal, not a claim that every recovery path is invalid. Interrupted partial temp writes deliberately require manual review, as documented, and are not another blocker.

### Inline wrapper

The prior discovery functions/classes are AST-identical to attempt22 and now inline, eliminating the separately installed helper/import path and helper-file-set issue. Exact argv, UID/GID49371/groups, cleared environment, identity/probe output, exact inventory-discovery and unknown126 remain. Standard-library imports only; no application execution, subprocess or root discovery in updater.

Fixed nine candidates/project, parent-FD O_PATH/O_DIRECTORY/O_NOFOLLOW anchoring, nofollow metadata, no content/listing/link-target reads, max16KiB JSON and five-second collection/encoding alarm retain the prior static review scope. Logical-path rename/non-atomic-snapshot and uninterruptible IO/blocked stdout limits remain. Existing probe text remains legacy identity/probe only by design, not a new capability advertisement. No actual target permissions, runtime DATA_DIR, Linux IO or SSH validation was performed.

### R22-1 closed at bounded proposal scope

REPORT56-61 now names one later evidence request: exact config.ts path, conditional dist/config.js only after relevance/active-reference evidence; approved path operators/literal roles; source/spans/symbolic DATA_DIR output; dynamic/unrecognized forms unresolved; no module execution, .env, value expansion or unrelated literals/dumps. Parser grammar/size implementation needs separate approval before read. This closes the missing finite-request deliverable without authorizing config reads. It intentionally does not resolve active DATA_DIR values; UNKNOWN remains a valid result. Do not expand it into blanket process/env inspection or treat code literals as runtime configuration.

## Independent validation and limitations

- Inspected candidate transaction_mock.py rerun via existing C:\Windows\py.exe -3 -I -B: **12/12 PASS**, exit0.
- AST parse updater/inline wrapper: PASS.
- All embedded payload bytes match inspected siblings; old/new receipt derivations independently PASS; inline helper functions/classes AST identity PASS.
- Additional no-OS state mock confirmed R23-1 using actual stage_state/operate, rather than the suite's stubbed stage_state.

Candidate suite mocks stage_state/tree_state/prepare/replace_pair/journal in high-level transaction tests. It therefore cannot detect R23-1 or prove real stage admission, low-level nofollow/rename/fsync/lock/crash behavior. Its test named exact_receipt_derivation checks payload equality and revision/file sets, not full derivation; this reviewer separately performed the derivation above. No endless mock campaign or real Linux test requested; add only the targeted state regressions with the fix. All test successes are static/mock evidence, not deployment or durability certification.

## Integrity

- Manifest **6916 bytes**, SHA256 `b7c82c377f9b57bbbffeb40c9326ec681e0e85782a5938c442a15bad87d04ac8`, requester match.
- upgrade.py **24798 bytes**, SHA256 `3bf09843034dc8a742538bb356b1d89b546b5b5635077b035abc07a9d5556572`, requester match.
- Candidate entries **14/14**, prior preserved files **125/125**, source50 **50/50** exact SHA256+bytes matches.
- Source baseline manifest **11487 bytes**, SHA256 `2a3a724e485bc00409acea22da741ad56bfc8b7650d7babbc51643995d6d07e1`; no inherited fullDiff regeneration.

## STOP

Fix R23-1 and reseal for independent review. Actual C receipt confirmation, staging/delivery/window and root deployment authorization remain outstanding; nothing installed or authorized here. Runtime/business NOT_VALIDATED; discovery NOT_RUN. Review allowlist contains only these public report/findings, external seal avoids recursion. No transfer, active job or pending result. STOP.
