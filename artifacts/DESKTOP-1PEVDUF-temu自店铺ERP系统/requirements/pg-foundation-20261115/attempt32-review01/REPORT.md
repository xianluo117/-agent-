# attempt32-review01 — independent review

## Verdict: STATIC_ACCEPT (scoped metadata preflight and updater candidate)

The sealed attempt32 candidate passes the requested static and fake-OS review scope. This is not Linux runtime, C installation, DB opening, backup consistency, active-DB, capacity adequacy, SSH/authentication or production acceptance. The old R29-2 closure remains unchanged and is outside this review.

## Scope and boundaries

Catalog checked first: browser, frontend design and Windows ACL diagnosis do not match this offline Python/preflight review; no skill/MCP invoked. No AGENTS.md found. Writer turn29 completion/stop is user-supplied history. No C/SSH/auth/agent/key/ACL/account-tool/DB/env/export/production/git/dependency/model operation, installation or delegation. Only the new review directory is written. No long planning or external research.

Read the full actual restricted wrapper, updater relevant functions/pins, README, tests, fixtures/evidence and manifest. The 42,429-byte updater includes the embedded payload assignment displayed as a long line; its decoded payloads and actual sibling files were independently checked. No production target was accessed.

## Preflight scope and dispatch

The wrapper keeps UID/GID49371 and supplementary groups `[]`/`[49371]` guards, exact argv, environment clearing, identity/probe/inventory behavior and unknown126. `parse_operation` and actual dispatch add only exact `db-source-preflight`; suffixed/unknown commands remain denied. The new command has no args/stdin/caller paths/shell. Existing discovery remains separate and no source/images/list/content/process/env collection was added.

The preflight is fixed to `/www/wwwroot/temuproductanlay/data/database` and three literal leaves: required main plus optional WAL/SHM. It uses anchored dir_fd traversal for `/`, `www`, `wwwroot`, project, `data`, database with O_PATH/O_DIRECTORY/O_NOFOLLOW/O_CLOEXEC; all ancestor entry/open/fstat/re-stat checks bind mode, uid/gid, size/timestamps and identity. Leaf stats are no-follow, regular-only, and globally rechecked for present/absent/type/identity transitions. No database open or content read occurs.

Source filesystem observation uses `os.fstatvfs` on the same anchored database directory FD, checks positive fragment size/nonnegative uint64 counters, and multiplies by **f_frsize**, not f_bsize. Free/available bytes and inodes are metadata observations; quota is UNKNOWN and zero is not interpreted as sufficient. Python integer arithmetic avoids overflow; JSON decimal strings avoid numeric precision issues.

Five-second SIGALRM, JSON <=16KiB, sanitized fixed errors, all-FD close attempts, timer disarm/handler restore before output and close-failure override are present. Missing Linux flags returns PLATFORM_UNSUPPORTED without workaround. These are code and fake-object conclusions; actual Linux O_PATH/fstatvfs behavior is unrun. No local authoritative Linux evidence was available in the workspace to prove or disprove fstatvfs(O_PATH) portability, so this review does not invent a blocker; the candidate honestly reports platform/metadata error if the real system rejects it.

## Updater, receipt and old-state compatibility

The updater uses fixed stage `/var/lib/pg-channel-a32-upgrade-20261116`, distinct from a23, exact A32 approval tokens and old receipt confirmation. It retains pending-journal refusal, exact stage/tree collision checks, root IDs/ancestors, account/spwd checks, payload pins, stable `/var/lib` lock, bounded nofollow reads, per-file replacement, receipt exactness and rollback/recovery guards. Existing stage absence is required at runtime but not observed here.

Actual old wrapper/receipt are attempt24 NEW payloads: old wrapper SHA `50a379...12a4` (7522), old receipt `894424...7e5a` (569). New wrapper SHA `3ac7f1...37c4b6` (13772) remains below the updater 16KiB read cap; new receipt SHA `58a4...b4d6c` (570). Receipt changes only revision32 and the existing restricted-wrapper hash/bytes; authorized_keys and file keys remain unchanged. No extra deployed helper/file is introduced.

Independent AST/payload checks confirmed: old wrapper/receipt bytes equal attempt24 new wrapper/receipt; new receipt independently reconstructs from revision32 plus new wrapper hash/length; existing discovery function/class AST remains unchanged; wrapper UID/GID/group guards reject fake uid/gid/group/argv deviations; all embedded payloads match sibling public files. Seven bundled Python files compile without execution or pycache creation.

## Tests and evidence limits

Ran the sealed `tests/preflight_mock.py`: **12/12 named methods PASS**, exit0. Coverage includes required/optional leaves, f_frsize != f_bsize arithmetic, ancestor symlink/open race/final drift, leaf appearance/disappearance/type changes, statvfs errors/invalid values, all-close/close-error, timeout/handler restoration, output cap, unsupported flags, exact dispatch/unknown126, pins, receipt and AST delta. Tests use AST-selected actual functions and fake OS/signal objects; they are not Linux filesystem or C runtime tests.

Independent compile/AST checks passed for wrapper, updater, generators and fragment. Independent guard negatives passed for wrong uid/gid/groups/argv. No real fstatvfs(O_PATH), O_PATH, rename, lock, signal, account, receipt, C install or SSH test was run.

The provided user report that the remote DB stopped writing is retained as unverified evidence only. It does not prove all workers/timers/WAL activity stopped. Next business step is lead-planned exact confirmation of DATA_DIR and exact main/WAL/SHM plus bounded resource/space metadata; this review does not request or perform it. No backup/export implementation is present or accepted.

## Integrity

- Candidate manifest: **8793 bytes**, SHA256 `0d5c962388b973d4c2d20be87fa5f9f4caf8931915240b9e86890a76171075ce`; **18/18** entries exact.
- Prior preservation: **312/312** exact hash/bytes.
- Source50: **50/50** exact hash/bytes.
- `restricted-wrapper.py`: **13772 bytes**, SHA256 `3ac7f1a85066613067a2411b78ec3c18347d4d040585d8853f9e0a2f9237c4b6`.
- `upgrade.py`: **42429 bytes**, SHA256 `cde305e4e4c9ad22f1a8e8c87d5c5706ccbe5dad720b294e3ca642a3c0e0290b`.
- Old wrapper: SHA256 `50a379a28ae82501e3d8890c44f57131ab0ce431b21d28edbb6ebbe633db12a4`; old receipt: `894424a45d9e1736812017df1358c8ae31bc73311a46a575ed91e075717b7e5a`.
- Preservation inventory SHA256 observed: `e05ac67ea6cf3227b8f54beff8c14db590ad41f865656e7f367ab8568eb6a4ae`.

The candidate itself was not modified. No transfer, commit, deployment or active background job.

## STOP

STATIC_ACCEPT is limited to the sealed offline implementation, payload/updater compatibility, and fake-OS contract. Linux/C runtime remains NOT_RUN; active DB, backup, capacity and business remain NOT_VALIDATED. Destination unassigned. STOP.
