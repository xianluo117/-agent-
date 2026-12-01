# attempt32-db-source-preflight — IMPLEMENTED / pending c41 review / NOT installed

Task pg-channel-20261116, requirement pg-foundation-20261115; session-5a6fa776-c573-43c6-8dae-463872d35d4f; B worktree D:\Code\temuproductanlay-pg-foundation-20261115, branch req/pg-foundation-20261115. Root approved implementation scope, NOT C installation/execution. Current catalog has no matching skill for this offline Python repair; no applicable AGENTS found. No research/delegation/background jobs, C connection/auth/agent/key/ACL/DB/service/account/global configuration changes occurred. MAIN/profile settings unchanged; no fallback/patch operation performed.

## What is implemented
Only one new exact original command: `db-source-preflight`, no args/stdin/caller paths/shell. UID/GID49371, supplementary-group guard, original identity/probe output and inventory-discovery function bodies remain unchanged. `parse_operation` membership and actual dispatch both include the new exact command; unknown or suffixed commands exit126. No new account/framework/helper on C.

Fixed metadata targets:
- `/www/wwwroot/temuproductanlay/data/database/temu-analytics.sqlite` required MAIN;
- literal same-name `-wal`, `-shm`, optional; missing is explicit ABSENT;
- the fixed containing database directory filesystem, not an export directory.

User confirmed actual DB path and excluded external images bytes. DB image references and all manual inventory relation rows are not changed/deleted/filtered. User reported stopped writing remains user evidence, not allwriter/WAL technical proof. No new questions about path/images capacity.

## Actual protections
The new operation uses the existing traversal pattern, with its own FD ownership ledger so cleanup failure cannot be hidden by the old open_dir helper. Open `/` using O_PATH|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC; walk only the five literal components www/wwwroot/temuproductanlay/data/database via dir_fd. Each component gets no-follow entry stat, open/fstat/entry recheck and exact dev/inode/mode/uid/gid/size/mtime_ns/ctime_ns comparison. Record parentfd/name/childfd/identity, keep every FD until final checks. No directory-read/listing requirement, no absolute reopen beyond '/'. No read/scandir/DB open or contents, no proc/env/images traversal. Missing Linux flags => UNKNOWN PLATFORM_UNSUPPORTED, no workaround.

Snapshot all three leaves using anchored dir_fd no-follow stat, before statvfs. Main must exist and all present leaves must be regular; symlinks/other types refused. Afterwards globally re-stat all three, including absent-to-present and present-to-absent. Revalidate each child FD and parent binding, and root FD/path, catching later ancestor rename/replacement. Ongoing hostile/root rename after checks remains a filesystem observation limitation, not a transactional snapshot or writer-lock proof.

statvfs is `os.fstatvfs` on the SAME O_PATH directory FD; directory identity checked on both sides. Unsupported OS/filesystem returns fixed PLATFORM_OR_METADATA_ERROR, not alternative path reopening. Free/available bytes use **f_frsize**, NOT f_bsize. Fragment size is positive integer, counters nonnegative uint64; invalid returns STATVFS_INVALID, not invented zero. Bytes/inodes/dev/inode values serialized as decimal strings; `totalObservedFileBytes` sums present MAIN/WAL/SHM only. quota UNKNOWN. Zero available space, if actually measured, is legitimate but never interpreted as sufficient.

A real SIGALRM5-second deadline surrounds collection and initial JSON encoding; TIMEOUT emits UNKNOWN exit124. All FDs tracked and every close attempted; timer disarmed before cleanup, handler restored, output delayed until cleanup complete. Any close/reset failure replaces result with UNKNOWN/CLOSE_FAILED exit2: no earlier success JSON. JSON <=16384 bytes; fixed sanitized error text only. SIGALRM is not a kill guarantee for uninterruptible kernel IO or blocked stdout; cleanup is not forcibly terminated. Success exit0 means metadata observation only, not quiescence, consistent backup, capacity adequacy or permission to export. All those result fields remain UNPROVEN/NOT_PROVEN.

## Corrected installable payload and mechanism
Old state is the successfully installed attempt24 NEW payload, not its historical pre-upgrade wrapper:
- OLD wrapper `50a379a28ae82501e3d8890c44f57131ab0ce431b21d28edbb6ebbe633db12a4`,7522 bytes.
- OLD receipt `894424a45d9e1736812017df1358c8ae31bc73311a46a575ed91e075717b7e5a`,569 bytes.
- NEW wrapper `3ac7f1a85066613067a2411b78ec3c18347d4d040585d8853f9e0a2f9237c4b6`,13772 bytes (< unchanged16384 updater read cap).
- NEW receipt `58a4cdc6e079ae851d953795d207c0070ebbc2ef06f784c7849f5b316dcb4d6c`,570 bytes.

Receipt update changes only revision32 and existing **files['restricted-wrapper']** hash/length; no extra `restricted-wrapper.py` tree entry. Modes/schema/authorized_keys bytes unchanged. Deployment tree remains `/var/lib/pg-channel-a15-5a6fa776` root-owned with existing modes. New fixed stage `/var/lib/pg-channel-a32-upgrade-20261116`, not old occupied a23 stage. Absence is REQUIRED at runtime before fresh upgrade, not observed on C here. Never delete/reuse old stage. Canonical equality plus pending-journal refusal/check/rollback/recovery/lock logic unchanged. Fixed tree temp names from the old mechanism retained; preexisting unknown/partial temps refuse rather than get adopted. Stable /var/lib lock coordinates cooperating calls only.

Offline deterministic generators now use A24->A32 approval markers and exact payload/PIN values. Updater function AST comparison differs only in main's approval token strings; stage constant and embedded payload/PIN assignments differ. Existing wrapper discovery AST remains unchanged except exact parse_operation membership and added branch. The embedded updater remains self-contained; decoded payload siblings are public review evidence. No updater invoked in development; same-dir replacement and rollback durability remain Linux-unvalidated.

## Failures retained and actual validation
Earlier in this unsealed attempt32, an initial shell generation call failed PowerShell parsing; make-upgrade then failed using AST Module as text. Failed static test logs tests.stderr.txt and tests-run02.stderr.txt remain B-local. Those substring tests were not runtime mocks; their failures also exposed actual implementation defects: absolute ancestor traversal, early success before close, no real alarm, wrong fragment unit, incorrect receipt key and wrong approval token source. These were corrected in production code, not hidden by weakening assertions. Full old failed assertion dumps/pycache omitted from public allowlist; no failure logs deleted.

Final tests execute ACTUAL AST-selected preflight functions with fake OS/FD/signal objects: **12 named methods PASS** (subtests not extra groups). Cover required/optional leaves, f_frsize!=f_bsize arithmetic, ancestor symlink/open race/final drift, leaf changes across statvfs/appearance/disappearance/type swap, statvfs failures/invalid values, all-close attempts and close-error UNKNOWN, deadline restoration/124, JSON cap, unsupported flags, actual dispatch/unknown126, decoded PIN bytes, receipt exact shape and unchanged updater AST except main tokens. Syntax AST checks include wrapper, upgrade and generators; no py_compile/runtime target access needed for final run. Earlier py_compile generated local pycache only, excluded from mirror. Mock outcomes do NOT prove Linux O_PATH/fstatvfs, SSH or production behavior. No installed scripts touched.

## Future use — no installation yet
README.md contains exact approval-gated upgrade/check/rollback and B-user command. Root verifies actual OLD receipt and wrapper identity before upgrade, signs/verifies public delivery using existing approved process, and separately approves installation/window. Pending journal.next always refuses, including recovery flag; no cleanup/adoption. Only infrastructure changed by future upgrade; root does not invoke discovery/business reads on behalf of B. User B interactive frontend remains the access route; Harness agent denial not retried.

Proposed future B backup root **D:\TemuData\pg-foundation-20261115** outside Git, with `original/<snapshot-id>`, `work/<run-id>`, `evidence/<run-id>`. This path was NOT created or inspected. One later user approval can cover exact layout/volume after they choose it. DB-only default; nonimage imports/labels/tasks only if contract necessary, never whole-data scan. Preflight reports source filesystem, not export placement or B target space; actual source export destination remains separate approval. No backup/export/checkpoint/transfer implementation here.

Original50 and all baseline prior artifacts verified hash/bytes unchanged. Public manifest lists modest exact scripts/payloads/test/final-evidence/report set, not source/DB/env/secrets. No C install/run. STOP for c41 independent review, no selfapproval.
