# Independent static review — pg-channel-20261116 revision3

**Decision: STATIC_ACCEPT — R1/R2 CLOSED.** No new confirmed blocking bug identified in the reviewed repair scope. This accepts the static repairs only, not execution, a functioning channel, runtime/business acceptance or a security certification. Writer STOP exit0 is requester-supplied, not independently verified process history.

## Review basis

Read the prior review directly at:
- `artifacts/requirements/pg-foundation-20261115/attempt15-revision2/review/REPORT.md`
- `artifacts/requirements/pg-foundation-20261115/attempt15-revision2/review/findings.json`

Both remain byte-identical to this reviewer's prior seals. The writer's inability to locate them, acknowledged in revision3 PLAN line 15 and status, does not prevent this review: supplied R1/R2 requirements and actual repairs were compared with the original exact findings. No sealed writer artifact was edited to correct that historical account.

Read revision3 PLAN, all three scripts, manifest, identity evidence, status and revision2 preservation inventory. Earlier instruction discovery found no applicable AGENTS.md; neither catalog skill applies to static review. No ACL diagnostic/repair was invoked.

## R1 — CLOSED at static scope

`generate-B-key.ps1:7-19` pins SID, fully qualified account name, machine and profile. It checks WindowsIdentity SID/name and MachineName (line 13), reads the SID-specific ProfileList entry (14), compares USERPROFILE, Windows profile API and registry profile to the pin (15-17), and constructs the ACL SID from the pin (18). These precede the first filesystem mutation at line 62. Missing metadata/errors/mismatches fail closed under ErrorActionPreference Stop. Name-only or unchecked caller-provided identity is no longer accepted.

This reviewer independently read only local identity/profile metadata, without executing the reviewed script. All observations match the sealed identity evidence and script pins:
- Account: `DESKTOP-1PEVDUF\ED`
- SID: `S-1-5-21-533151087-2283670699-2648333728-1001`
- Machine: `DESKTOP-1PEVDUF`
- USERPROFILE, GetFolderPath(UserProfile), SID-specific registry ProfileImagePath: all `C:\Users\ED`

These observations corroborate the intended B identity; they do not grant authorization to use it. Exact protected ED/SYSTEM/Administrators ACL construction and verification remain at lines 31-59. Unique task child, existing non-reparse profile/.ssh, worktree exclusion and collision checks remain at 20-30. Only the new child/private key would receive ACL changes; no ancestor edit was introduced.

## R2 — CLOSED at static scope

`provision.py:51-57,180` requires effective UID and GID 0 before any creation/account operation. `trusted_parent()` at 44-49 rejects nonzero-GID setgid ancestors, and line 185 checks the ancestor chain. Each creation checks its direct parent again.

- New directory: lines 63-71 create exclusively, inspect new inode UID/GID before chmod, and validate exact resulting ownership/mode/type.
- New file: lines 158-171 use O_EXCL/O_NOFOLLOW, fstat UID/GID and regular/single-link checks before fchmod/write, recheck ownership, then verify exact path/mode/content.
- Complete tree: lines 142-156 verify root/.ssh, every expected entry's ownership/modes/types/bytes, absence of extras, full expected set and traversal errors.
- Ordering: lines 211-220 complete creation and full-tree verification before groupadd at 221; lines 222-223 repeat root-ID and full-tree checks before useradd at 224. Final inspection remains at 228.

Static cases: nonzero effective GID fails at 180 before creation; nonzero-GID setgid /var/lib fails at 185 before creation; unexpected new inode ownership fails before mode/content operations and before account changes; missing/extra/drifted tree entries fail before the account tool. Root-group setgid inheritance is compatible with GID 0, while directory chmod removes inherited special mode bits on the new directory. No chown/fchown or ancestor repair was added. Modes remain directories/wrapper 0755, authorized_keys 0644 and receipt 0600 despite umask 077.

These are control-flow conclusions, not executed tests. Concurrent hostile root/same-user mutation is outside the explicitly stated exclusion model. Unexpected filesystem semantics may still leave a refused partial tree requiring manual review; the fix does not promise automatic cleanup or crash atomicity.

## Retained controls and scope limitations

- Interactive PS5 native keygen invocation still omits `-N`; nonempty passphrase is a manual prerequisite, not enforced/verified by this script. ACL success, console behavior, encryption and agent behavior were not tested.
- Exact known B binary paths are unchanged from revision2's metadata-only verification: `C:\Program Files\OpenSSH\ssh-keygen.exe` and `ssh-add.exe`. No binary execution, new installation search or signature/compatibility certification occurred in this review.
- Forced wrapper is byte-identical to revision2: exact argv, UID/GID/groups, and identity/probe only; key restrictions still disable forwarding/PTY/user-rc. No business-path capability was added.
- Effective sshd/Match/PAM review and independent host-key verification remain future prerequisites. The acknowledgement flag is not proof or authorization. Locked password `!` may still deny public-key login; no unlock or config repair is authorized.
- Missing spwd fails at 195-198 before state creation; missing PUBLICkey.pub fails in build at 99 before mutation. No fallback installation/interpreter search was introduced. Actual revision3 PUBLICkey.pub is absent, verified by path existence only.
- Collision refusal, exact receipt, complete-state no-op, partial-state refusal and constrained rollback remain. Receipt loss/interrupted writes/deletion can require manual review. Advisory locking does not exclude unrelated account administrators; no runtime race/crash guarantee is given.
- No reviewed script was executed/imported. No source/code edit, ACL operation, key operation, private-key read, C connection, C mutation or mirror transfer occurred. Only read-only metadata/hash commands and the three review-artifact writes were performed. C is untouched by this reviewer and its state remains unverified.

## Exact hash/byte verification

| Evidence | Result |
|---|---|
| Revision3 mirror-allowlist.json | 3630 bytes; SHA256 `87f7d57f6548a7f9cf26a36873175851b936a9c7e9e0e0042de5c76496a1e621`; exact supplied match |
| Revision3 manifest entries | 7/7 SHA256 and byte-length matches |
| Revision2 preservation inventory | 11/11 matches, including prior report/findings/review allowlist |
| Original attempt15-channel bundle | 7/7 matches against preserved inventory |
| Original source files | 50/50 matches against attempt14 manifest |
| attempt14 manifest | 11487 bytes; SHA256 `2a3a724e485bc00409acea22da741ad56bfc8b7650d7babbc51643995d6d07e1` |

Original50 preserved. Inherited base/fullDiff claims were not recomputed as a Git patch. All hash checks read file bytes without executing content.

## Handoff / STOP

R1/R2 closed; no required code change from this scoped static review. Future operations still require explicit separate lead authorization and the plan's prerequisites. Key remains absent; runtime/business remain NOT_VALIDATED / NOT_ACCEPTED. Any future generated public key requires new exact-byte evidence/manifest review; do not mutate the sealed revision3 bundle. Review mirror allowlist covers REPORT.md and findings.json only; its seal is reported externally to avoid self-hash recursion. Destination unassigned; nothing transferred. STOP.
