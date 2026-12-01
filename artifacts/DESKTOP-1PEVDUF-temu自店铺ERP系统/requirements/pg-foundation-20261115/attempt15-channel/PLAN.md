# attempt15 dedicated B → Linux C channel — STOP FOR LEAD REVIEW

Task `pg-channel-20261116`; attempt `attempt15-plan`; requirement `pg-foundation-20261115`.
B is this Windows session, not C and not an inferred WSL distribution. No C connection, keyscan, provisioning, business precheck, production read, export, process stop or database operation occurred.

## Delivery status — important blocker
The local sandbox refused Set-Acl on the newly created empty B private directory before ssh-keygen ran. The single narrower-operation approval request was unavailable (no approval channel). **No key pair exists, no public key/fingerprint can honestly be supplied, and private ACL verification is NOT complete.** No insecure fallback was used. The empty directory is retained; no attempt14 files were changed. `scripts/generate-B-key.ps1` is the complete future local procedure, not execution evidence. PUBLICkey.pub is intentionally absent, not a fake placeholder. Do not approve/apply this bundle until the B key is generated with verified ACLs and the exact public bytes and new hashes are reviewed.

The ACL diagnosis skill was loaded following this failure. This is an expected permission-setting restriction, not an unexpected read/write failure; no ancestor repair, permission broadening, owner repair, or policy bypass was attempted. No browser skill applies. No applicable AGENTS file was found in the workspace discovery or checked ancestors D:\ and D:\Code. The prior WSL availability query was denied; no WSL workaround was attempted.

## Trust and scope
Target supplied but unverified: `94.249.174.107:2243`, claimed hostname `kvm17711`, project `/www/wwwroot/temuproductanlay`. The project path is NOT authorized for this channel and is never inspected by either script.
Expected host ED25519 fingerprint: `SHA256:Cbhc+QW4gHjXVDu2Di+fL9S9ajGVV36LUurWPdpZCP0`.
No raw host public key was supplied. Later, obtain the complete raw ED25519 host public key via an independently trusted operator/console channel; locally compute `ssh-keygen -lf <public-host-key-file> -E sha256`, compare exact fingerprint and key type, then construct a dedicated known_hosts entry `[94.249.174.107]:2243 ssh-ed25519 <verified-base64>`. A network scan alone is not independent verification. Never autoaccept, TOFU, StrictHostKeyChecking=no, or change global SSH configuration. This turn does not obtain or write known_hosts.

## Options compared
1. **Selected, subject to review:** unique dedicated nonprivileged C account + B-only ED25519 key + forced command + restricted login shell. Small auditable mutation surface; account/key lifecycle and host trust still need review. Cannot run future business tasks without a new exact allowlist/review.
2. Existing low-privilege C identity: less setup but unknown privileges/collisions and shared lifecycle; not selected.
3. Root/shared-root/A private-key copy/agent forwarding: expressly forbidden, not a fallback.
4. A-intermediary business precheck: expressly forbidden; supersedes attempt14 Linux-plan proposal. A may only apply the exact reviewed channel setup using its already-working root connection.
5. Existing C Harness: unverified; no searches/install/configuration authorized. WSL on B is unnecessary to the selected Windows-B/Linux-C transport.

## Exact C proposal
Account/group `pgb_a15_5a6fa776`, fixed UID/GID `49371` (collision means refuse, never select another silently). Locked password, no supplementary groups, no sudo, no shared account, no home skeleton/mail spool/subuid/subgid allocation. Root-owned home `/var/lib/pg-channel-a15-5a6fa776` mode 0755; root-owned `.ssh` 0700; authorized_keys 0600; receipt 0600; restricted-wrapper 0755. Only these NEW channel paths get permissions; no chmod/chown of the project or existing paths.

`restricted-wrapper.py` is BOTH the account login shell and the forced authorized-key command. It accepts exactly `identity` or `probe` via SSH_ORIGINAL_COMMAND. Identity emits dedicated UID/GID and actual kernel hostname only; probe emits static protocol capabilities. No parameters, filesystem probes, shell interpretation, subprocess, stdin use, file read, write, arbitrary command or business path. Python isolated mode ignores PYTHONPATH and user site customization. Reject empty command, interactive shell, PTY, SFTP/SCP, rsync, shell metacharacters, alternate argv, unknown commands, unexpected UID/GID/groups. Root filesystem/Python integrity remains a trust prerequisite, not a container boundary.

Authorized-key options combine `restrict`, explicit no-forwarding/no-pty/no-user-rc and exact forced command. Existing sshd must support these options and honor its normal authorized_keys path. Do not alter sshd to make this work. Existing global AuthorizedKeysCommand, certificate trust, environment acceptance, PAM rules, password/account-lock rules and user rc behavior require operator review before activation; this script does not claim to audit or override them. Locked accounts may be denied even with a public key on some systems: fail closed and request a separate reviewed remedy, never unlock automatically. Shell not in /etc/shells may also deny access; do not edit that file.

## Provision/check/rollback procedure — NOT EXECUTED
Stage the exact reviewed public-only bundle in a root-controlled staging directory (not the project). `provision.py`, `restricted-wrapper.py`, and future `PUBLICkey.pub` must be siblings there. Source artifact PUBLICkey.pub will live in bundle root; copy it explicitly into staging, not with a recursive tree copy. Match every file to sealed SHA256 and bytes before use. There are no installs; existing Python3 (with spwd support), shadow account utilities, Linux /proc and OpenSSH are prerequisites. Missing prerequisite => refuse, not install.

After lead review only, A uses its existing root identity without sudo:
```
/usr/bin/python3 -I provision.py check
/usr/bin/python3 -I provision.py apply --approved LEAD-REVIEWED-EXACT-BUNDLE
/usr/bin/python3 -I provision.py check
```
The acknowledgement token is NOT approval; the lead must authorize exact bytes, paths, account IDs, key and impact. No command above was run on C here. Check reads only dedicated channel state/account metadata, never project or business data; it does not verify network reachability or host identity.

Apply requires all resources absent, or exact complete receipt/account/files (no-op). Foreign name/UID/GID/home, symlink, hardlink, content/mode/group drift, unexpected files or missing receipt => refuse and preserve. Cooperating runs serialize on existing /var/lib with advisory flock; A must prevent unrelated concurrent account-management changes during the short transaction. System useradd/groupadd use their normal account-database locking. There is no claim of crash-atomic multi-file provisioning. Partial owned states refuse apply; rollback is available only when all remaining resources match the exact bundle receipt. A crash before receipt creation leaves an empty collision directory for explicit manual review; it is never silently adopted/deleted. Failure stderr is sanitized rather than dumping account credentials.

Rollback, also separately approved, same exact bundle:
```
/usr/bin/python3 -I provision.py rollback --approved LEAD-REVIEWED-EXACT-BUNDLE
```
Verifies exact receipt, file bytes/modes, identities and no extra files; refuses if dedicated UID has running processes. Never kills/stops anything. Removes only dedicated user/group and individual known files; no recursive rm, no userdel -r. Absent is a no-op. Partial interrupted rollback can be retried if remaining state matches; receipt-loss/collision needs manual review. Account utilities may leave system audit records and account-file backups; rollback is semantic removal, not byte-for-byte restoration of /etc or log erasure. Existing accounts, keys, projects and services remain untouched.

## Later B acceptance gate (not this turn)
Only after lead approval, verified raw host key, successful A channel setup and separate approved connection window:
Use explicit port/user/key and dedicated known_hosts with `-F none`, `IdentitiesOnly=yes`, `IdentityAgent=none`, `BatchMode=yes`, `StrictHostKeyChecking=yes`, `GlobalKnownHostsFile=none`, `HostKeyAlgorithms=ssh-ed25519`, `ForwardAgent=no`, `ClearAllForwardings=yes`, `RequestTTY=no`, `PermitLocalCommand=no`, `ProxyCommand=none`, `ProxyJump=none`, `ControlMaster=no`, `ControlPath=none`, `UpdateHostKeys=no`. No global client changes. Windows OpenSSH version compatibility must be checked locally; unsupported option => stop.
Approve exact identity/probe invocations only. Separate negative-test approval should cover `id`, `sh`, empty command, `probe extra`, SFTP and forwarding attempts; expect denial, not business access. No such tests were executed. Merely opening an authenticated no-command transport does not grant a shell or data path. Any future data path requires separate exact path/operation/output approval and a newly reviewed wrapper; do not generalize this to project access.

## Impacts and risk
C setup would write only new dedicated channel files plus system account/group/shadow databases and ordinary OS audit/backup records through existing utilities. It consumes one UID/GID and permits two fixed informational responses. It does not install packages, restart/reload sshd/services, touch project permissions, read production/DB/env/secrets, export business content or write databases. Dedicated-account shadow lock checking is solely channel administration, never logged or exported. Key generation would write B's unique owner-only private directory and the PUBLIC half here; private material must never enter git, source bundles, mirrors, logs or chat. The private directory is under the workspace only because that is the current writable boundary; do not stage the workspace wholesale, and relocate it to an approved B-only credential location before any future source export.

## Evidence, four states, mirror
1. Plan/artifacts: DRAFT_COMPLETE_WITH_KEY_BLOCKER, scripts statically reviewed only, Linux runtime untested.
2. B credential/channel: BLOCKED_PERMISSION_APPROVAL_UNAVAILABLE, no private or public key generated.
3. Lead review/C provisioning: PENDING_REVIEW / NOT_EXECUTED.
4. Runtime/business acceptance: NOT_VALIDATED / NOT_ACCEPTED; Q2 remains stopped.

Base HEAD `dd1ca17d55643718161143865fdda061a3645a30`; inherited attempt14 fullDiff `dbf2a50940848a9e72a32abcae34e223cff552c78e07061dde9d8129cdf6c88f`. All 50 attempt14 source-file hashes/lengths were checked locally, unchanged. No source/DB/env/private credentials are mirrored. Mirror is an explicit manifest of public-safe plan/scripts/sanitized evidence only; no actual transfer, destination host or absolute destination root is authorized. Exact destination paths in the manifest are relative to a future lead-selected mirror root, never C/project. The manifest itself is sealed separately to avoid recursive self-hashing.
