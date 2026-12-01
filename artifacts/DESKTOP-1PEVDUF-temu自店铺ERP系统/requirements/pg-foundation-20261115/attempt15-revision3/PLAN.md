# attempt15-revision3 — STATIC DRAFT / STOP FOR INDEPENDENT REVIEW

Task: pg-channel-20261116; attempt: attempt15-plan; revision: 3; session: session-5a6fa776-c573-43c6-8dae-463872d35d4f.
Requirement: pg-foundation-20261115. This supersedes the original proposal for future use only; original attempt15-channel artifacts and attempt14 source/evidence are preserved.

## Authorization and four states
1. Revision draft: syntax-checked only; independent static review REQUIRED in a separate session AFTER writer STOP. No self-approval, no delegated reviewer running now.
2. B credential: NOT_GENERATED; prior ACL/key operations are NOT retried. No PUBLICkey.pub exists. Future manual steps below are a proposal, not current authorization.
3. C channel: NOT_CONNECTED / NOT_PROVISIONED / PENDING_LEAD_REVIEW.
4. Business/runtime acceptance: NOT_VALIDATED / NOT_ACCEPTED; Q2 stopped. This is an identity/probe-only stage, NOT a data channel. All future data reads require later exact path/operation/output allowlist approval and a new wrapper review.

No ACL manipulation, key operation, ssh-agent operation, C connection/keyscan, install, global SSH configuration change, business precheck, production read/export, service stop or database operation is performed this turn. No applicable AGENTS.md was found; ancestors D:\ and D:\Code checked. No catalog skill matches static edits/syntax checks. The previously loaded ACL skill does not authorize another ACL operation.

## Revision3 repair scope: R1/R2 only
The user supplied R1/R2 findings in this turn. Revision2 plan/scripts were read in full. No separate revision2 review findings/report file was located by artifact filename/content searches; do not represent an unavailable report as read. Return to the SAME independent reviewer after writer STOP; findings are proposed repaired, not self-accepted.

R1: read-only WindowsIdentity observation binds the script to exact `DESKTOP-1PEVDUF\ED`, SID `S-1-5-21-533151087-2283670699-2648333728-1001`, machine `DESKTOP-1PEVDUF`, profile `C:\Users\ED`. Windows profile API, USERPROFILE and SID-specific ProfileList registry value all matched. See `evidence/readonlyidentityevidence.json`. Script repeats these exact comparisons before any mutation and builds the ACL principal from the pinned SID only after verification. No name-only or caller-supplied identity acceptance. Public output is the exact revision3 path below; private material stays in the unique approved-profile .ssh child, outside worktree. Missing metadata or mismatch fails closed without mutation.

R2: effective UID AND GID must be zero before any filesystem mutation. Trusted ancestor checks reject any setgid parent with nonzero GID before creating a child; direct creation-parent checks repeat immediately before each mkdir/open-create. Each new directory inode is checked UID/GID 0:0 before mode changes, then exact mode/type is checked. Each new file descriptor is fstat-checked UID/GID 0:0 and regular/single-link before fchmod/write, then verified again and by exact path/content. Full expected filesystem tree, ownership/modes/types/bytes and no extras are verified before groupadd AND again before useradd. No fchown/chown, ancestor mode changes or automatic ownership repair. Unexpected ownership aborts and preserves partial state, never proceeds to account creation. Existing no-concurrent-administrator requirement remains; checks are not a defense against hostile concurrent root mutation. Revision3 receipt separates it from prior bundles.

## Retained revision2 design (not new scope)
- B private directory moves OUTSIDE Git worktree to the existing B USERPROFILE\.ssh directory, unique task child. Neither profile nor .ssh is created, re-owned or permission-modified. Script refuses missing/reparse ancestors, wrong user, worktree path and collisions.
- Exact protected ACL on NEW task directory and NEW private file: approved ED SID, SYSTEM S-1-5-18, Administrators S-1-5-32-544, each Allow FullControl, no extra/deny/inherited rules. Owner ED. Directory inheritance flags ContainerInherit+ObjectInherit, propagation None; private file inheritance/propagation None. All fields re-read and verified, not merely entry count. Administrative principals deliberately retain necessary rights. No ancestor repair or broad recursive change.
- Interactive passphrase replaces PS5-unreliable `-N ''`; script never reads the private key, captures keygen output, starts a transcript or logs passphrases. User must enter a NONEMPTY passphrase; script cannot prove passphrase strength/encryption without reading the private key and does not claim to.
- Root-owned C home/.ssh are 0755; authorized_keys is 0644 (PUBLIC key/options), no dedicated-user write rights. Receipt remains 0600; wrapper 0755. inspect, creation and revisioned receipt record these exact modes/owners/bytes/hashes. fchmod on new file descriptors defeats umask 077 truncation of public-read modes. No permission changes to preexisting project/ancestors.
- spwd is an explicit prerequisite; Python 3.13+ missing spwd fails closed before any channel mutation. No installation, alternate interpreter search, full shadow dump or automatic shadow parsing fallback.
- Locked password `!` remains intentional. Effective sshd/PAM channel-only precheck is required before apply via acknowledgement flag, but flags are NOT authorization or proof. Public-key login success is not promised.

## Minimal reliable B manual steps — FUTURE ONLY
First obtain independent review and explicit permission to execute on B in a normal interactive ED PowerShell session where Windows file permissions can be set. Do not rerun under this task's current prohibition. Do not use Start-Transcript, terminal recording, redirection, CI or paste a passphrase into a command. Verify the reviewed script SHA256 against the sealed manifest first. If C:\Users\ED\.ssh is missing or redirected, STOP for a separately reviewed setup; this script will not create/repair ancestors. Confirm installed binaries shown below exist, do not install/search alternatives automatically.

Exact working directory:
`D:\Code\temuproductanlay-pg-foundation-20261115`

Exact script:
`D:\Code\temuproductanlay-pg-foundation-20261115\artifacts\requirements\pg-foundation-20261115\attempt15-revision3\scripts\generate-B-key.ps1`

Exact PUBLIC output (absent today):
`D:\Code\temuproductanlay-pg-foundation-20261115\artifacts\requirements\pg-foundation-20261115\attempt15-revision3\PUBLICkey.pub`

In that future interactive session, use these variables/commands, ONCE only:
```powershell
Set-Location -LiteralPath 'D:\Code\temuproductanlay-pg-foundation-20261115'
$Script = 'D:\Code\temuproductanlay-pg-foundation-20261115\artifacts\requirements\pg-foundation-20261115\attempt15-revision3\scripts\generate-B-key.ps1'
$PublicKey = 'D:\Code\temuproductanlay-pg-foundation-20261115\artifacts\requirements\pg-foundation-20261115\attempt15-revision3\PUBLICkey.pub'
$SshRoot = 'C:\Users\ED\.ssh' # pinned approved B profile; script independently verifies SID/profile
$PrivateDirectory = Join-Path $SshRoot ('pg-channel-20261116-attempt15-r3-' + [guid]::NewGuid().ToString('N'))
$PrivateKey = Join-Path $PrivateDirectory 'id_ed25519'
& $Script -PrivateDirectory $PrivateDirectory
# Enter and confirm NONEMPTY passphrase at the native ssh-keygen prompts.
# On ANY error: STOP, preserve state, do not retry or relax permissions.
```
No -ExecutionPolicy Bypass, sudo, elevation workaround or ancestor ACL change. Keep `$PrivateDirectory`/`$PrivateKey` variables in that local B session; do not publish private material. Public fingerprint inspection and signed-in-user ssh-agent loading are separate future manual steps, only after successful generation/verification:
```powershell
& 'C:\Program Files\OpenSSH\ssh-keygen.exe' -lf $PublicKey -E sha256
# Use the already available approved local Windows ssh-agent as ED; never A's agent.
& 'C:\Program Files\OpenSSH\ssh-add.exe' -t 3600 $PrivateKey
# Enter passphrase only at its interactive prompt. Agent absence/error => STOP.
```
No automatic Start-Service/Set-Service/install; if the existing agent is unavailable, obtain a separate setup decision. Do not use ssh-add -L/-l logging or agent forwarding. An agent-enabled future client must use the approved local agent, explicit identity PUBLIC file and IdentitiesOnly=yes; the original plan's IdentityAgent=none would deliberately disable this route and is superseded for that route only. It is not permission to connect. Loading a key into an agent does not verify C identity. Later unload only this identity (`ssh-add -d $PrivateKey`) manually; never clear all agent identities. No agent operation happens now.

After generation, create a NEW public-only evidence/manifest revision containing PUBLICkey.pub, verified public fingerprint and sanitized ACL assertions. Do not mutate this sealed revision3 manifest or mirror any private directory. Lead must review exact public bytes before A provisioning.

## C trust and planned channel-only precheck
C supplied but unverified: 94.249.174.107:2243; claimed hostname kvm17711; project /www/wwwroot/temuproductanlay is not accessed or authorized by this channel.
Expected ED25519 host fingerprint: `SHA256:Cbhc+QW4gHjXVDu2Di+fL9S9ajGVV36LUurWPdpZCP0`.
Obtain complete raw ED25519 host PUBLIC key via independently trusted console/operator channel, compute fingerprint locally, require exact match, then write an explicitly approved dedicated known_hosts entry for `[94.249.174.107]:2243`. No autoaccept/TOFU/StrictHostKeyChecking=no. No network keyscan now; a future scan alone is not independent verification.

After separate lead approval, A may perform ONLY channel configuration inspection and reviewed account/key setup using its existing root identity (no sudo); not business precheck. Before apply, operator must approve exact existing sshd binary/config paths and B's actual source address/hostname used for Match evaluation. Do not assume defaults or scan unknown install/config paths. Planned effective-config invocation template, not executable until placeholders are explicitly approved:
```
<approved-existing-sshd> -T -f <approved-active-sshd-config> -C user=pgb_a15_5a6fa776,addr=<approved-B-source-IP>,host=<approved-B-hostname>,laddr=94.249.174.107,lport=2243
```
Inspect locally only relevant channel fields: usepam, pubkeyauthentication, authenticationmethods, passwordauthentication, kbdinteractiveauthentication, authorizedkeysfile/command/commanduser, strictmodes, forcecommand, permittty, permituserrc, permituserenvironment, acceptenv, allow/deny users/groups, trustedusercakeys/authorizedprincipals settings, forwarding/permitopen/permitlisten and chrootdirectory. Include Match effects and OS/PAM account lock/expiry/shell policy assessment scoped to the proposed account. Full sshd output/config contents are NOT mirrored; retain only approved sanitized conclusions. No host private keys, business config, project/DB/env or user environment reads. If the invocation/path/scope needs more access, STOP for exact approval. Config review cannot prove PAM authentication success; `!` may deny public-key login with or without UsePAM depending on platform/policy. Do not unlock, change PAM/sshd/shells files, reload or restart anything. Incompatibility => STOP/new design review, not automatic remediation.

## Exact C design and operations — NOT EXECUTED
Account/group pgb_a15_5a6fa776; fixed UID/GID 49371. Collision => refuse. No supplementary groups, sudo/sharedroot, shell access, subuid/subgid allocation, home skeleton or mail spool. Root-owned new tree `/var/lib/pg-channel-a15-5a6fa776` and `.ssh` 0755; authorized_keys 0644, wrapper 0755, receipt 0600. Other users can read the PUBLIC key/options and wrapper; only root writes. No project chmod/chown.
Wrapper is both login shell and forced command. Exact original commands `identity` (dedicated UID/GID, actual hostname) and `probe` (static capability string) only; refuses arbitrary arguments/empty shell/SFTP/SCP/rsync. No eval/subprocess/path reads/writes. `restrict` plus explicit no-agent/no-port/no-X11/no-pty/no-user-rc authorized-key flags deny forwarding and PTY. Trusted OS/Python remains a prerequisite, not a container. Existing unrelated authentication mechanisms require the precheck above; unsupported options => fail closed.

A stages only exact approved public bytes in an independently approved root-controlled staging directory OUTSIDE project. Place provision.py, restricted-wrapper.py and future PUBLICkey.pub as siblings (public artifact is at bundle root, so copy explicitly, not recursively). Verify manifest SHA256/bytes first. No install; existing Linux tools Python with spwd, useradd/groupadd/userdel/groupdel, /proc and compatible OpenSSH required. Then, only after review:
```
/usr/bin/python3 -I provision.py check
/usr/bin/python3 -I provision.py apply --approved LEAD-REVIEWED-EXACT-BUNDLE --channel-config-reviewed
/usr/bin/python3 -I provision.py check
```
Check is channel-state read-only, not a business/network probe. Apply absent => creates dedicated state; exact complete => no-op. Any name/UID/GID/home/content/type/link/mode/group collision/drift => refuse without adopting it. Revision1/revision2 receipts are NOT adopted as revision3. Partial owned transaction => no automatic resume; review then exact rollback if safe. Before-receipt crash leaves a collision requiring manual review. Parent advisory lock serializes cooperating calls only; A must exclude unrelated simultaneous account operations. Multi-file operations are not crash-atomic. Default account-tool audit/backup effects remain possible.

Rollback requires same bundle/public key and explicit approval:
```
/usr/bin/python3 -I provision.py rollback --approved LEAD-REVIEWED-EXACT-BUNDLE
```
Verifies exact owned remaining state; refuses unexpected paths/content/permissions/account drift or active dedicated UID processes. Removes only dedicated account/group and fixed channel files, no recursive deletion/userdel -r/process kill/service stop. Absent => no-op; missing prerequisites/receipt loss => fail closed/manual review. Rollback preserves audit history and does not restore system account databases byte-for-byte.

Impacts: NEW channel files plus ordinary account/group/shadow database utility writes/audit backups only. No source/production/db/env export/read, install, global config, service change, business precheck or dbwrite. Shadow query is only dedicated locked-account metadata through spwd, never printed/exported. No promise of working login.

## Options and future tests
Selected: dedicated B key + minimal C account with two fixed operations, subject to independent/lead approval. Existing low-privilege account has unknown permissions/lifecycle, not selected. Root/sharedroot/A key copy/agent forwarding forbidden. A-intermediary business reads explicitly forbidden. C Harness installation/search and WSL are unnecessary and not authorized.
Future separately approved connection window: strict dedicated known_hosts, explicit port/account/public identity+approved B agent, no global configs/proxy/control multiplexing/forwarding/PTY/local command/update-hostkeys. Use only exact identity/probe; independently approve negative tests for unknown commands, SFTP and forwarding. Even successful identity/probe is NOT a data-channel approval or business/runtime acceptance.

## Evidence/mirror/reviewer handoff
Original50 hash/length verification and original bundle byte-preservation recorded in evidence; base dd1ca17d55643718161143865fdda061a3645a30; inherited fullDiff dbf2a50940848a9e72a32abcae34e223cff552c78e07061dde9d8129cdf6c88f (raw patch not regenerated). Source/DB/env/private material never mirrored. Exact public-only files and destination-relative paths are in mirror-allowlist.json with hashes/bytes; destination root unassigned and no transfer. Manifest seal separately reported to avoid self-hash recursion.
Separate independent reviewer AFTER STOP must assess ACL exactness/PS5 interactive behavior, C traversal/receipt modes/umask, account collisions and interrupted rollback, spwd fail-closed behavior, effective sshd/PAM prerequisites, identity-only scope and all artifact hashes. Syntax checks are not execution tests, security certification or reviewer acceptance. Await independent review and lead decision; do not selfapprove.
