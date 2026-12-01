# attempt23-installable-discovery — executable infrastructure proposal, NOT deployment approval

Task pg-channel-20261116; requirement pg-foundation-20261115; session session-5a6fa776-c573-43c6-8dae-463872d35d4f. Sole writer. c41 turn6 review exit0 reported by root; attempt22 preserved, not amended. No matching catalog skill (browser/ACL/modal do not apply), no applicable AGENTS in workspace/checked ancestors. No research, C connection/auth/agent/key/ACL/service/account change, no private access, no application module execution. No deployment approval. Independent same-c41 review and root approval required before any C update.

## Package and exact old receipt derivation
scripts/upgrade.py is a self-contained fixed-path Python updater. It embeds ONLY PUBLIC old/new wrapper, old/new receipt and expected authorized_keys bytes; sibling decoded payload files are review evidence, not arbitrary input paths. No runtime package reads or arbitrary path/command arguments. No account tools/subprocess, account recreation, group change, sshd/PAM/default changes or production-path access in updater.

Old wrapper from sealed attempt21: SHA256 4d54d026498da63d64796874ad3165b696fd9d928ee90fbc0e5ffdd09ffe1a5b,831 bytes, deployed root:root0755. Old receipt was derived by executing ONLY AST-extracted pure build() from sealed attempt21 provision.py with its exact wrapper/public key and constants; no provision main/OS operations. Sorted JSON/LF serialization and uid/gid/modes/file hashes match original construction. Derived old receipt SHA256 **86268a26e89cff4354e4bad71df2e0f8b880b0fd50f7a8868953c36063bfec39**,567 bytes. This is deterministic expected bytes, NOT a new observation of actual C receipt. Root MUST confirm actual receipt has this hash via separately approved infrastructure-only read before install. No dynamic TOFU: required explicit --required-old-receipt-sha256 validates64 lowercase hex and must equal the pinned derived hash. Any mismatch stops before staging or changes; do not supply an arbitrary observed digest to bypass expected bytes.

New inline wrapper SHA256 50a379a28ae82501e3d8890c44f57131ab0ce431b21d28edbb6ebbe633db12a4,7522 bytes. Old helper's functions/constants are textually inlined unchanged; no separate helper deployed. Existing identity/probe text and unknown-command126 retained. New receipt revision23 enumerates exactly the same tree files, new wrapper hash/size and unchanged authorized_keys. New receipt SHA256 894424a45d9e1736812017df1358c8ae31bc73311a46a575ed91e075717b7e5a,569 bytes. No account/key fingerprint change. Receipt old and new are exact public metadata, not credentials.

## Fixed paths, permissions and admission
Only managed paths:
- channel `/var/lib/pg-channel-a15-5a6fa776`: root:root0755, `.ssh`0755, authorized_keys0644, wrapper0755, receipt0600;
- NEW updater stage `/var/lib/pg-channel-a23-upgrade-20261116`: root:root0700, `old-wrapper.backup`, `old-receipt.backup`, `journal`, optional transaction `journal.next`, all0600;
- exact transient channel names `.a23-wrapper.next`0755 and `.a23-receipt.next`0600, absent in complete state.

Only existing ancestors /,/var,/var/lib are examined for real root:root directories, no group/other write/setgid. No ancestor mutation. Stage rejects symlink/hardlink/type/owner/mode/extra files; unexpected directories/files preserve+stop. Channel exact one-level contents and .ssh exact authorized_keys validated (not recursive production scanning). Regular files nofollow, single-link root:root exact modes, <=16KiB bounded reads and stat/fstat identity check. Canonical wrapper/receipt bytes must exactly equal one of the embedded old/new versions, never arbitrary. New inodes uid/gid0 verified, chmod only newly created inode, no chown. Effective uid AND gid0 required.

Account read-only verification matches exact pgb_a15_5a6fa776 uid/gid49371, expected home/shell/gecos, unique UID/GID, no supplementary groups, locked password! via spwd. Missing spwd fails closed. No shadow value emitted, no database dump. Root authority here is only for channel infrastructure updater; installed wrapper STILL runs as uid49371, never root privilege for inventory.

A stable exclusive nonblocking flock on existing `/var/lib` inode is shared across all updater invocations and stage creation; it is never unlinked. This also coordinates with prior provision's same parent lock. Lock is advisory; root must exclude unrelated noncooperating administrators/updates and active session transition window. No service stop. This design is not a defense against malicious concurrent root. Stage is retained after rollback, never removed or recycled automatically.

## Transaction and check/recovery behavior
Before mutation: verify explicit confirmation, root IDs/ancestors, payload hashes, account, channel and stage exact state. `upgrade` only admits old complete tree with stage absent; committed new complete is an idempotent no-op. Fixed stage backup bytes written O_EXCL,fsynced, verified, journal PREPARED. Wrapper then receipt replaced by os.replace of individually verified/fsynced SAME-DIRECTORY temp files, with directory fsync after each. Pair replacement is NOT atomic as a pair. Journal COMMITTED only after exact newcheck. No extra deployed helper; full complete file set matches receipt.

On a caught failure after successful PREPARED, updater attempts restore only if backups/journal/tree/temp bytes are all owned expected old/new states. Restore journals ROLLBACK, replaces exact old wrapper+receipt, marks ROLLED_BACK. Original failure retained; recovery failure emits fixed secondary marker and preserves state. No recursive removal, no arbitrary cleanup. Known complete verified transaction temp files may be unlinked/recreated; partial/foreign temp bytes stop without deletion. Top-level failure output is deliberately generic and sanitized; check output reports fixed journal/wrapper/receipt state, never raw file content.

Crash states:
- Before PREPARED or during backup/journal initial creation: incomplete stage is refused and retained; tree remains old. No automatic adoption/deletion. Root manual exact-state review required.
- After PREPARED with canonical old/new pair or exact known temps: check reports partial and nonzero. After root approval use `rollback --recover-partial`; only PREPARED/ROLLBACK journals qualify.
- Truncated temp or truncated journal.next, unknown inode/hash/mode, missing canonical file, unexpected entry: preserve+stop, no automatic restoration; root must separately approve exact manual recovery. Safe refusal is preferable to deleting unknown state.
- New complete but PREPARED (crash before commit): recover-partial restores OLD, it does not silently commit the upgrade.
- COMMITTED complete: check succeeds; separately approved rollback requires exact NEW pair and valid backups.
- ROLLED_BACK complete: check/rollback no-op; new upgrade is refused because stage retained. No automatic stage removal/reuse.

Ordinary rollback on partial state refuses without recover flag; check never creates stage/journal or replaces files. Mixed state, temps, journal mismatch return nonzero. No old provision check/rollback while upgraded: its receipt pin intentionally differs. Use this updater for new-state checks/rollback; once old exact state restored old check is valid again. Original oldstage and all sealed a21 artifacts untouched.

## Commands — future ONLY, explicit root confirmation and approval
No commands below ran on C. Root must first independently read actual exact channel receipt infrastructure hash (not app data) and compare to derived hash. Package signature/trusted delivery and exact manifest verification are external root procedures; this bundle does not invent signing credentials.
```
/usr/bin/python3 -I upgrade.py check --required-old-receipt-sha256 86268a26e89cff4354e4bad71df2e0f8b880b0fd50f7a8868953c36063bfec39
/usr/bin/python3 -I upgrade.py upgrade --required-old-receipt-sha256 86268a26e89cff4354e4bad71df2e0f8b880b0fd50f7a8868953c36063bfec39 --approved ROOT_APPROVED_A23_UPGRADE
/usr/bin/python3 -I upgrade.py check --required-old-receipt-sha256 86268a26e89cff4354e4bad71df2e0f8b880b0fd50f7a8868953c36063bfec39
/usr/bin/python3 -I upgrade.py rollback --required-old-receipt-sha256 86268a26e89cff4354e4bad71df2e0f8b880b0fd50f7a8868953c36063bfec39 --approved ROOT_APPROVED_A23_ROLLBACK
# Only after separately approved interrupted-transaction recovery:
/usr/bin/python3 -I upgrade.py rollback --required-old-receipt-sha256 86268a26e89cff4354e4bad71df2e0f8b880b0fd50f7a8868953c36063bfec39 --approved ROOT_APPROVED_A23_ROLLBACK --recover-partial
```
Tokens attest prior approval, not authorization themselves. Future root executes reviewed updater directly using existing root identity, no sudo/shared-root/A-key-copy/forwarding. No production paths in updater. Root must authorize staging script delivery/execution; no installation is performed here.

## Discovery unchanged / permissions
Exactly9 local-default candidates under literal `/www/wwwroot/temuproductanlay`: data; data/database; data/database/temu-analytics.sqlite; data/images; data/imports; data/backups; data/temp; data/zhihou-inbound-labels; data/zhihou-inbound-tasks. Plus project metadata. No files read, no listing/scandir, no recursion, no environment/cmdline dumps or external path enumeration. Anchored O_PATH/O_DIRECTORY/O_NOFOLLOW with nofollow entry metadata and inode comparisons unchanged. Symlinks report/block, never traverse. Required uid49371 existing search/metadata rights on exact ancestors only; permission errors report exact path, no auto permissions changes. DATA_DIR remains unresolved. JSON<=16KiB,5-second signal timer, exit2 error/124 timeout/126 denial. Timer not hard kill for uninterruptible IO/blocked output; concurrent renamed pinned directories are not an atomic filesystem snapshot. Rootowned wrapper is NOT root execution.

USER evidence retained: identity fields correct but exit unrecorded CtrlC; probe0; not-allowed126. Not Harness auth; agent denied, no retries. Root reports channel complete. No discovery run or business/PG acceptance.

## R22-1 finite NEXT evidence request — documentation only, not added to command
ONE later request, pending root approval of BOTH exact content paths and parser before any C read:
1. `/www/wwwroot/temuproductanlay/apps/server/src/config.ts`
2. `/www/wwwroot/temuproductanlay/apps/server/dist/config.js` ONLY if an exact source/compiled reference later establishes its relevance/active-path basis; do not assume it is active or even present.

Extract only AST-recognized `path.resolve`/`path.join`, import.meta/fileURLToPath/dirname path-resolution relationships and string literals for DATA_DIR resolution basis plus database/images/imports/backups filenames. Allowed output fields: source path, source-span positions, symbolic DATA_DIR (never its value), approved path operator and literal segments for those roles. Reject dynamic expressions/unrecognized forms as UNRESOLVED. Never execute/import modules, evaluate expressions, read .env contents, expand environment values or emit unrelated literals/property values. B evidence config.ts imports .env; that grants NO env read. Any parser implementation/size/AST grammar must be submitted and reviewed before read; this request does not ship/enable a content reader and does not claim compiled path active. No process/environment/config dump or broader file enumeration. If active reference remains unknown, say UNKNOWN; do not broaden the metadata command.

## Tests and preservation
12 AST-extracted mock tests: upgrade happy/idempotent, exact rollback, failed replace automatic restore+primary preservation, partial crash explicit recovery, check partial refusal, mismatches no mutations, recovery-failure primary preservation, prepare failure preserving old tree, embedded payload/receipt equality, inline dispatch/denial, no subprocess/account-tool API. Filesystem/account/lock/rename/fsync portions NOT executed on Linux; high-level transaction primitives mocked. Not actual crash durability/runtime/SSH acceptance. Exact old receipt derivation and embedded hashes independently tested locally against payload files. AST syntax checked; no real application access.

Source50 and prior channel bundles hashed unchanged. Delta contains only infrastructure wrapper/updater payload changes, no app source. Base dd1ca17d55643718161143865fdda061a3645a30; inherited fullDiff dbf2a50940848a9e72a32abcae34e223cff552c78e07061dde9d8129cdf6c88f. Four states: IMPLEMENTED_PENDING_C41_ROOT_REVIEW; CHANNEL_USER_EVIDENCE_NOT_HARNESS_AUTH; C_UPDATE_NOT_AUTHORIZED_NOT_RUN; BUSINESS_NOT_VALIDATED. No delegation/background jobs. Public manifest exact paths/hash/bytes; no private/source/db/env mirror, no transfer. STOP after seal.
