# attempt21-mail-parent-candidate — sealed for c41 independent review, NO C authorization

Task pg-channel-20261116; requirement pg-foundation-20261115; sole writer session-5a6fa776-c573-43c6-8dae-463872d35d4f; workspace D:\Code\temuproductanlay-pg-foundation-20261115; branch req/pg-foundation-20261115.

Current workspace/ancestor AGENTS discovery found none. Catalog and .roo skill directory matched: browser, ACL diagnosis and modal UI do not apply to this static change, so no irrelevant skill invoked. No C/auth/agent/ACL/private-key attempts, no research or business reads, no global/system permission changes, no commit/push/merge/deploy. All work is in new attempt21; no writes in prior bundles/review directories.

## Exact approved delta
Only production function `mail_snapshot` changes (AST comparison verifies every other production function identical to attempt20). The exact textual unified diff, including test adaptations, is `evidence/delta.diff`; hunk headers identify old/new changed line ranges. `evidence/delta-scope.json` records AST scope proof. No re-design of account tools/approval/receipt/rollback.

A real `/var/mail` directory is additionally accepted with **uid0, gid8, exact permission mode02775**, iff **grp.getgrnam('mail').gr_gid == 8**. This exception is only used for the formerly rejected group/other-write branch, not a broad replacement of the old strict branch. Previously accepted strict real `/var/mail` directories remain accepted. Wrong writable mode (including0775,02777,03775), wrong UID/GID, non-directory or mail-name lookup failure/mismatch refuses. Lookup is exact getgrnam('mail') and reads gr_gid only; no member enumeration/getgrall added to the mail code. The existing unrelated dedicated-account group audit is unchanged. Lookup is repeated at snapshot end for the exception, so within-snapshot group-resolution drift fails as well.

All OTHER real ancestors retain exact prior root-owner/type/no-group-or-other-write rules. No exception is applied to `/`, `/var`, `/var/spool`, or the dedicated `/var/lib` tree. No chmod/chown, group changes, login.defs/default edits or mail tree writes.

`/var/spool/mail` MUST now be a root-owned symlink whose readlink value is exactly `../mail`. Absolute `/var/mail`, reverse links, other lexical forms, two real mail directories, cycles/chains and unknown aliases fail closed. `/var/mail` is already lstat-validated as a real directory; `/var/spool` and `/var` are real validated ancestors, so this one lexical alias maps to that observed inode without resolving arbitrary paths. The observed parent dev/inode/mode/uid/gid/link target are re-lstatted and bound across pre/post; no numeric inode is pre-pinned. Dedup uses the validated `/var/mail` parent inode, inspecting the equivalent leaf once. Alias metadata drift/parent replacement/mode or group drift stop.

Mail leaf operations remain **lstat-only**, with no exists swallowing, contents, hashes, create/delete, directory listing or recursive traversal. FileNotFoundError for a leaf means candidate absence only after all required parent metadata is validated and rechecked; parent missing and other permission/IO exceptions refuse. Any existing inode, including dangling link/empty file/directory, refuses before channel mutation. Any new leaf or mapping drift after useradd stops and hands control to root, without cleanup. useradd failure finally still observes mail, preserves the primary exception and emits only a fixed secondary marker if observation also fails. These paths/functions are unchanged from attempt20 apart from the bounded parent admission logic.

## Important concurrency/trust limit
**Members of group mail can concurrently create a same-name leaf under mode02775. These observations detect unexpected artifacts; they are NOT protection from malicious mail-group members and do not prove absence throughout the transaction.** No useradd side-effect attribution is inferred solely from a newly observed leaf. It may originate from another writer. Root must manage the controlled execution window and handle unexpected artifacts separately. No cleanup is attempted even when the leaf is empty.

The actual channel integrity boundary remains the independently validated **root-owned dedicated `/var/lib/pg-channel-a15-5a6fa776` tree**, not trust in `/var/mail` or its group. There is no transfer of mail-tree trust to wrapper, authorized_keys or receipt. Existing root-concurrency limitations and fail-closed identity/mode/collision behavior remain.

## Retained channel behavior
UID/GID49371, account pgb_a15_5a6fa776, --system, no-K/--key/no-F, password!, home/shell/comment/no-home/no-group/no-log-init unchanged. Explicit --approved LEAD-REVIEWED-EXACT-BUNDLE and --channel-config-reviewed gates retained. Exact run argv allowlist, root euid/egid0, setgid/new-inode/full-filesystem checks, bounded sanitized stderr, check/receipt/rollback unchanged (AST proof).

Three deploy inputs remain siblings under scripts/: provision.py, unchanged restricted-wrapper.py, unchanged PUBLICkey.pub copied from attempt20. Wrapper SHA256 4d54d026498da63d64796874ad3165b696fd9d928ee90fbc0e5ffdd09ffe1a5b. Public SHA256 16f23a656e32365893acb9d97f2bd5fc955fadaa8981c15225a905f4297fc94b, inherited verified ED25519 fingerprint SHA256:o6WOIZEOEZmDiV30GLvHbTTA0ESdX3U6x8nrSAqgFgo. No key generation/fingerprint command/agent query this turn. Private never read/hashed/copied.

Root channel tree/home/.ssh0755, public authorized_keys0644, wrapper0755, receipt0600 unchanged. Receipt version/schema unchanged, no adoption of foreign state. Rollback only exact owned channel state and account/group; no mail deletion, userdel-r, process kill or production scan. Original A rollback absence/stage retained remains prior observation, not rechecked here.

## Tests actually run
1. Original sealed attempt20 suites rerun against original attempt20 code without modifications: **14 static +18 mail =32 PASS**; logs old-static.txt/old-mail.txt reside ONLY in attempt21.
2. Candidate suites: **14 static +26 mail =40 PASS**. The previous18 mail scenarios were retained/adapted: reverse alias and two-real-directory cases now require refusal per new spec; base fixture is required exact symlink. Eight new test methods cover exact exception/no gr_mem access, wrong UID/GID/mode, wrong path, group failure/mismatch/drift, absolute/unknown aliases, alias owner, and pre/post inode/mode/gid/alias drift. Subtests not counted as separate methods.
3. Copied prior reviewer `attempt20-executable-candidate/review/main_integration_mock.py` to candidate tests/. Its existing `parents[1]/scripts/provision.py` now resolves to attempt21; five existing case bodies retained, only stdout runner adapted for safe UTF8 capture. **5 integration PASS**: actual AST main/runner wired to fake Popen, both approval failures precede IO, mail precheck precedes mutation, successful useradd/new spool stops, failed useradd retains primary and observes postcheck.
4. Python AST syntax PASS; production scope comparison PASS. Outputs explicitly UTF8. All OS/account/mail interactions in tests are mocks, no real Linux tools or denied nested spawn retry. Original32+candidate45 are overlapping regression runs, NOT77 unique security scenarios or real C acceptance.

## Future review/execute gates — NOT EXECUTED
c41 independent review must assess exact parent exception, alias narrowing, lookup/no-members, trust limits, tests/diff and manifest. Root must then read approved bytes and separately authorize C window/new root-owned non-project staging. This turn authorizes static implementation/tests only. Existing sshd/PAM channel-only gate and spwd prerequisite retained; no unlock/install/sshd/global changes. Target supplied 94.249.174.107:2243/kvm17711; independently verify raw ED25519 host public key SHA256:Cbhc+QW4gHjXVDu2Di+fL9S9ajGVV36LUurWPdpZCP0 before any future B connection, no autoaccept. No project /www/wwwroot/temuproductanlay read/write.

Only after separate exact approval, in root-approved staging with all three manifest-verified sibling inputs:
```
/usr/bin/python3 -I provision.py check
/usr/bin/python3 -I provision.py apply --approved LEAD-REVIEWED-EXACT-BUNDLE --channel-config-reviewed
/usr/bin/python3 -I provision.py check
# separately authorized exact-state rollback, never mail cleanup:
/usr/bin/python3 -I provision.py rollback --approved LEAD-REVIEWED-EXACT-BUNDLE
```
No commands above ran. Actual system/mailspool behavior and SSH remain unaccepted. Expected mutations of a future authorized apply: dedicated channel files plus account/group/shadow tool audit/backup effects only; any mail artifact stops for root. No business/data-channel extension; wrapper only identity/probe.

## Preservation, states and seal
Base dd1ca17d55643718161143865fdda061a3645a30; inherited fullDiff dbf2a50940848a9e72a32abcae34e223cff552c78e07061dde9d8129cdf6c88f, not regenerated. Original50 verified. Baseline covers previous attempt15-channel/revision2/revision3/attempt16/attempt18/attempt19/attempt20 including present review artifacts, never writes them. Source50 content is not mirrored. `evidence/preservation-before.json` and status provide exact hash/bytes verification.

States: candidate PENDING_C41_INDEPENDENT_REVIEW_ROOT_READ; B user-reported key loaded/Harness blocked/no retry; C NO_CONNECTION_NO_APPLY_AUTHORIZATION; runtime/business NOT_VALIDATED_NOT_ACCEPTED. Public-safe manifest uses actual listed file count, exact paths/hash/bytes; no source/DB/env/private material. Destination unassigned, no transfer. Delta is solely channel provisioning/test code, not ERP/business source. No subagents/background jobs. STOP after seal, no selfapproval.
