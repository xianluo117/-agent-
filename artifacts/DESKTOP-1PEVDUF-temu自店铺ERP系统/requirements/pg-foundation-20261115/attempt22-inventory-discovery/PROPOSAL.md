# attempt22-inventory-discovery — fixed metadata proposal, NOT installation authorization

Task pg-channel-20261116; requirement pg-foundation-20261115; session session-5a6fa776-c573-43c6-8dae-463872d35d4f. Root approved implementation proposal only. No C connection, installation, auth/agent/key/ACL attempts, research, subprocess inventory, service/PG/database operations or application source changes. Current catalog reviewed: browser/ACL/modal skills do not match; no applicable AGENTS found in workspace/checked ancestors. No Harness facts are needed beyond recorded denial; no retry or assumed authentication.

## Current evidence, accurately attributed
USER interactive evidence: identity output channel=pg-channel-20261116-attempt15 uid=49371 gid=49371 hostname=kvm17711, but exit not recorded due CtrlC; probe protocol=1 identity,probe only exit0; not-allowed exit126. Root reports C check complete. These are USER/root observations, NOT Harness authentication. Harness agent remained denied previously and is not retried. They do not authorize discovery or prove data-path access.

## Minimum first-stage protocol
One exact new SSH original command `inventory-discovery`, no parameters or stdin. Existing identity and probe output/behavior retained; every other command still exits126. Wrapper executes a fixed infrastructure helper in-process using runpy, no shell/subprocess/user code import. Helper root-owned does NOT mean privileged: wrapper still enforces uid/gid49371 and only empty or49371 supplementary groups; no sudo/root execution, no writable privileges/group additions. Root installs only reviewed channel infrastructure; B user performs discovery, not A.

JSON protocol1: literal project, candidate basis, unresolved runtimeDataDir, max10 records, path/type/uid/gid/octal mode/size or fixed error status and requiredPermission. No filenames outside exact allowlist, link targets, file content, inode IDs, environment/cmdline/config dumps. JSON ASCII/UTF8 <=16384 bytes including LF. Fixed5-second SIGALRM while collecting/encoding; timeout exit124; metadata/permission/symlink/race/platform/output-limit errors exit2; complete bounded result (including absent candidates) exit0; unknown operation126. Five-second signal timer is not an OS hard kill guarantee for uninterruptible filesystem IO or a blocked stdout; no process control added. Per-record ABSENT is not proof production data is absent elsewhere.

Use no scandir at all: exact-name no-follow stat is smaller/safer than listing even filtered directory entries. Directory depth <=3 below project, nine candidate paths fixed at source build time; no wildcard/recursive tree enumeration. No business record/export. Leaf candidates never opened, only no-follow stat metadata. Directory opening uses Linux O_PATH|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC relative to already-open parent FDs, avoiding directory-read permission and following link swaps. Initial chain is literal / -> www -> wwwroot -> temuproductanlay; all must be real directories. Each directory compares no-follow entry before/open fstat/entry again and aborts observed inode/mode/ownership race. Descendants opened relative to the anchored fd, not a re-resolved absolute string. Leaf symlink metadata is reported but target never read/followed; intermediate symlink status reports blocked exact path, never traversed.

Containment is exact membership plus safe components, not prefix matching. Parent FD anchoring prevents a later pathname swap from redirecting access to a different inode, but a concurrent rename can detach an already-open directory from the visible project path. The result is an observation of pinned directories, not an atomic snapshot or defense against a malicious privileged filesystem mutator; root must assess this residual and run in a stable window. No real C race/permission test is claimed.

## B source evidence and exact permissions/path list
Only local B `apps/server/src/config.ts` read; SHA256 20f269fe8f498d7a8615b17150b2c165bd81884464521195a0191be181b625b5. No source copy in mirror.
- Lines6-9 derive workspaceRoot relative to server code.
- Lines14,30-34 use configured DATA_DIR if present; otherwise data (or data/test in test mode). This DOES NOT resolve production C DATA_DIR. C environment/.env not read.
- Lines65-74,78-79 name database/temu-analytics.sqlite, images, imports, backups, temp, zhihou-inbound-labels and zhihou-inbound-tasks under that chosen data root.

Requested metadata allowlist (every path literal under /www/wwwroot/temuproductanlay):
1. project itself
2. data
3. data/database
4. data/database/temu-analytics.sqlite
5. data/images
6. data/imports
7. data/backups
8. data/temp
9. data/zhihou-inbound-labels
10. data/zhihou-inbound-tasks

All are local-default candidates, not asserted active production paths. Test data/test, browser/profile/runtime trees, security/zhihou-credential.key, .env, config files, backup/import/image child names and DB sidecar contents are excluded. No runtime external path value is known or invented. DATA_DIR/BROWSER_DATA_DIR/configured external references remain UNRESOLVED; no external enumeration. No content-read parser proposed in this first stage. If more resolution is necessary, root must separately approve an exact file and narrowly non-secret parser; no blanket .env or process inspection.

Permissions needed by uid49371: existing search on each literal ancestor /,/www,/www/wwwroot,project and candidate intermediate data/database; metadata lookup for exact leaf entries. O_PATH does not require directory listing/read; no DB/file read permission requested. For EACCES/EPERM report exact attempted path and exact containing parent whose search/metadata access failed; cannot infer ACL-vs-mode cause from errno. No automatic chmod/chown/ACL/group changes. Linux O_PATH availability required; unsupported platform reports fixed error. Infrastructure helper requires account read and wrapper read/execute only, from root-owned directory. Missing rights => report/stop, not a request to broaden automatically.

## Install delta and receipt incompatibility — ROOT REVIEW REQUIRED BEFORE INSTALL
Old deployed expected wrapper path `/var/lib/pg-channel-a15-5a6fa776/restricted-wrapper`, root:root0755, SHA256 4d54d026498da63d64796874ad3165b696fd9d928ee90fbc0e5ffdd09ffe1a5b (831 bytes). Candidate new wrapper and helper exact hashes/bytes are in this bundle manifest. New helper target `/var/lib/pg-channel-a15-5a6fa776/inventory_discovery.py`, root:root0644, not writable by uid49371; wrapper stays root:root0755. Rootowned home0755/.ssh0755, authorized_keys0644 unchanged; no account/group/sshd/PAM/default/project permissions change. Public key/forced command path stays unchanged. Do not install inside project.

CRITICAL: existing receipt pins old wrapper hash and exact file set; old provisioning inspect/rollback rejects both modified wrapper and extra helper. Current active receipt is not read here or overwritten. This bundle intentionally does NOT supply an executable installer/provisioning rewrite and does NOT authorize using old rollback against an upgraded tree.

Precise separate update/rollback design for root review (not run):
1. Verify root-observed exact old complete channel state, old wrapper hash/mode/owner, old receipt bytes/hash, existing key unchanged, no helper/backup-path collisions. Review and approve signed/exact manifest bytes via existing trusted root channel; no signing key is fabricated by this bundle.
2. Choose explicit root-only non-project staging/backup paths in a separately approved transaction. Back up ONLY old public wrapper/receipt and retain their exact digests before any update. Do not use whole-tree/production copying. Root must define rollback-to-old exact artifacts before installing; unknown current receipt => STOP.
3. Stage candidate helper and wrapper exclusively with exact modes/owners, verify hashes; helper first, wrapper last by same-directory atomic replacement avoids dispatching missing helper. Intermediate state cannot be represented as old complete receipt. During transaction root excludes concurrent provisioning/check/rollback operations; no service stop requested.
4. An UPDATED exact-state receipt/check/rollback specification must enumerate helper and new wrapper bytes/modes. Root must approve it and its transactional ordering separately; the old receipt/schema alone is insufficient. This is an explicit installation blocker, not concealed under a wrapper-only change. Do not edit sealed attempt21 or silently regenerate its receipt.
5. Upgrade rollback must first verify exact upgraded public files and no unknown changes, atomically restore verified old wrapper, then remove ONLY exact owned helper if matching, restore exact backed-up old receipt; never recursive remove or remove app files. Old receipt is considered valid only when original exact state restored. If any mismatch/concurrency/partial state ambiguity => preserve, stop root review. No user/group removal and no mailbox action.

This small wrapper/helper proposal remains practical and bounded; installer lifecycle is intentionally separated from the data discovery scope. C installation must wait for independent review and root's exact update/rollback approval. No claim that this bundle is immediately installable.

## One B interactive command, ONLY after installation/lifecycle approval
If Harness remains denied, user on B runs once using the already-existing absolute config; do not retry Harness agent or regenerate keys:
```powershell
& 'C:\Program Files\OpenSSH\ssh.exe' -F 'D:\Code\temuproductanlay-pg-foundation-20261115\artifacts\requirements\pg-foundation-20261115\attempt21-mail-parent-candidate\interactive\B-C.ssh-config' temu-c-channel inventory-discovery
$InventoryExit = $LASTEXITCODE
Write-Output "inventory-discovery exit=$InventoryExit"
```
No execution occurred here. Exit255 => transport/auth/PAM unverified, stop without auto retry. Exit2 => bounded metadata/permission failure, root reviews exact reported path, no automatic changes. Exit124 => timeout, stop. Exit126 => operation not installed/allowed, stop. No arbitrary shell or follow-on file read. Preserve JSON only for root review, not a data export.

## Evidence/tests/preservation
Tests cover exact-operation parser and actual wrapper dispatch, component allowlist rejection, O_NOFOLLOW/O_PATH flags, symlink no-open, inode race rejection/FD cleanup, permissions without raw error leakage, symlink leaf metadata without target, JSON cap, and no listing/content/subprocess APIs. AST/mock only; no live Linux/C inventory, filesystem traversal, auth or install. New delta file shows exact wrapper/helper additions, not business source. Source50 and prior channel artifacts hash/bytes verified; source refs are metadata citations only.

Four states: proposal PENDING_INDEPENDENT_REVIEW_ROOT_INSTALL_DELTA; channel USER_VERIFIED_PROBE_AND_DENIAL_IDENTITY_EXIT_UNRECORDED_NOT_HARNESS_AUTH; discovery NOT_RUN; business/PG NOT_VALIDATED. Base dd1ca17d55643718161143865fdda061a3645a30; inherited fullDiff dbf2a50940848a9e72a32abcae34e223cff552c78e07061dde9d8129cdf6c88f, not regenerated. No delegates/background jobs. Public-only manifest exact count/path/hash/bytes; no source/DB/env/private, no transfer. STOP after seal for root review.
