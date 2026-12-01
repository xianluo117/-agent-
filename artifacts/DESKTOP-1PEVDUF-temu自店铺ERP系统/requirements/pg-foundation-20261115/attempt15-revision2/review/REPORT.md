# Independent static review — pg-channel-20261116 revision2

**Decision: REQUEST_CHANGES.** Static review only; no runtime acceptance, execution authorization, or security certification. Writer STOPPED exit0 is supplied by the requester, not independently observed process history.

## Scope and boundaries

Read PLAN.md, all three scripts, manifest/seal, status and preservation evidence. No AGENTS.md was found in the workspace or at D:\AGENTS.md / D:\Code\AGENTS.md. Neither available skill matches static review; no unexpected access denial occurred and no ACL diagnostic/repair skill was invoked.

Only report, JSON findings and review mirror allowlist were written beneath this review directory. No source/script edits, ACL operations, key operations, script execution/import, binary execution, network connection, C operation or mirror transfer occurred. Local read-only PowerShell commands inspected metadata and computed byte hashes. PUBLICkey.pub is absent at the revision2 bundle root. No private-key contents were inspected. C remains untouched by this reviewer; its current state and login viability are unverified.

## Required changes

### R1 — High: approved B identity is not pinned to its SID

**Location:** `scripts/generate-B-key.ps1:7-10,22,26,40-45`; related claim `PLAN.md:16`.

The script obtains the current user's SID, but authorizes only the final name component `ED` (line 9). It then treats that same unchecked SID as the approved ED principal in both ACL construction and verification. A different local/domain account named ED passes; the verification proves internal consistency, not equality with the approved B account. USERPROFILE is also accepted from the environment without an independently approved profile binding. This does not meet the plan's explicit approved-ED-SID assertion.

**Required fix:** obtain the approved B ED SID and profile path via separately approved read-only identity evidence; pin the SID and profile binding in the reviewed configuration/script and require exact equality before any directory creation or ACL/key operation. Fail closed if that approved identity is unavailable. Retain exact SYSTEM/Administrators entries and the prohibition on ancestor edits. Do not substitute another name-only or caller-supplied-unvalidated SID check. Reseal the changed bundle for independent review. No identity/ACL/key operation is authorized by this finding.

### R2 — Medium: root UID is checked, but required group ownership is not established before mutation

**Location:** `scripts/provision.py:35-38,44-47,118-125,134,165-178`; required ownership `PLAN.md:18,69`.

`entry()` requires every managed inode to have UID/GID 0, but the creation path establishes only modes. Effective UID 0 (line 134) does not imply effective GID 0. A root-UID process with a nonzero effective GID creates wrong-group state under an ordinary parent; a root-owned, non-writable, setgid `/var/lib` with nonzero GID also passes `trusted_parent()` and imposes that group on the new tree. The code does not assign GID 0 to its new inodes. It can therefore create the receipt, key files and account/group before the final inspection rejects ownership, leaving partial state whose own inspection/rollback refuses the wrong-GID files. This is not an ancestor-permission repair request.

**Required fix:** establish UID/GID 0 on exclusively created channel inodes before account mutation and validate the complete filesystem state before groupadd/useradd, or fail closed before mutation on all relevant effective-GID/setgid-parent conditions and verify new ownership before account changes. Any ownership operation must be confined to positively identified newly created channel inodes, never `/var/lib` or other ancestors/preexisting objects. Preserve collision refusal, receipt protections and umask-independent modes. Document static cases for nonzero effective GID and nonzero setgid-parent inheritance; no execution is authorized now.

## Static assessment of remaining requested controls

- **Precise ACL shape:** lines 23-50 construct protected owner/current-SID + SYSTEM + Administrators Allow FullControl ACLs, check exactly three principals, inheritance/protection, owner, rights, propagation and inherited flags. Directory uses ObjectInherit/ContainerInherit; private file uses no inheritance flags. This is a sound shape check conditional on fixing R1 and successful future Windows behavior; not proof that ACL changes have worked.
- **Private path and ancestors:** lines 10-21 restrict to a GUID-shaped task child of USERPROFILE/.ssh outside the worktree, require existing non-reparse profile/.ssh, and refuse existing private/public destinations. Only the new child/private file receive ACL changes. Concurrency exclusion is explicitly required; no atomicity against hostile same-user/admin races is claimed. Profile identity binding remains R1.
- **PowerShell 5.1/passphrase:** native invocation at line 59 omits `-N`, avoiding empty-string argument loss. It relies on interactive native passphrase prompts and checks exit status. Nonempty passphrase is a manual prerequisite, not enforced or verified; the plan explicitly discloses that limitation. No passphrase capture, transcript or private-key read is implemented. Actual console behavior, encryption, agent compatibility and permissions remain untested.
- **Known B installation only:** metadata inspection found `C:\Program Files\OpenSSH\ssh-keygen.exe` (990000 bytes) and `C:\Program Files\OpenSSH\ssh-add.exe` (729392 bytes), both ordinary Archive files with FileVersion 10.4.0.0 / ProductVersion OpenSSH_10.4p1 for Windows. These are the exact paths in the script/plan. Existence/version metadata is not an execution, signature or compatibility test. No alternate installation was selected.
- **C modes/umask:** root tree and .ssh are explicitly chmod 0755; authorized_keys uses 0644, wrapper 0755, receipt 0600. New file fchmod defeats umask 077, and directory chmod restores traversal. Receipt encodes modes, ownership, hashes and byte lengths. GID establishment remains R2.
- **Forced wrapper:** the key has restrict plus explicit forwarding/PTY/user-rc prohibitions. Wrapper is login shell and forced command, checks exact argv, UID/GID/groups, clears environment after reading SSH_ORIGINAL_COMMAND, and permits only exact identity/probe. No subprocess/eval/business-file access. Python isolation and trusted OS/interpreter are prerequisites. Effective sshd policy must prevent other authentication/command mechanisms bypassing intended key restrictions.
- **Collision/idempotency/rollback:** fixed account/name/UID/GID/home, receipt, type/link/content/mode and unexpected-path checks reject drift. Complete state is no-op; partial apply refuses. Rollback validates state and checks dedicated-UID processes, removes only fixed paths/account/group and has no recursive deletion or process killing. Advisory locking serializes cooperating calls only. Receipt loss, interrupted writes or interruption between receipt unlink and root rmdir require manual review, not automatic recovery; PLAN lines 78-84 disclose the fail-closed limits. Runtime race/crash behavior is not certified.
- **Locked account/PAM gate:** apply requires explicit channel-config acknowledgement (lines 137-138), separate from the approval token. PLAN lines 62-66 require approved effective sshd/Match/PAM assessment, warn that `!` can prevent public-key login and forbid automatic unlocking/config edits. The acknowledgement is not machine-verified evidence or authorization. No login success is inferred.
- **spwd fail closed:** prerequisite import occurs at lines 149-152 before creation; account-specific shadow access is not logged. Missing spwd/import failure aborts. No interpreter search/install/shadow-dump fallback.
- **Missing public key fail closed:** build reads PUBLICkey.pub at line 75, validates ED25519 form/wire encoding and builds files before inspect/mutation. Absent key aborts all modes, including rollback, as documented. This was established by static control-flow review, not by running the script.

## Exact-byte preservation evidence

All checks recomputed SHA256 over file bytes plus byte length, without executing reviewed content:

| Evidence | Result |
|---|---|
| Revision2 manifest | 3171 bytes; SHA256 `5c108c7756fe73ed79260234e1b5b1bcd55092046e019e5f672a68a48aab2929`, exact supplied match |
| Revision2 manifest entries | 6/6 hash and byte-length matches |
| Prior bundle preservation | 7/7 hash and byte-length matches |
| attempt14 source manifest | 11487 bytes; SHA256 `2a3a724e485bc00409acea22da741ad56bfc8b7650d7babbc51643995d6d07e1`, matches prior status anchor |
| Original source files | 50/50 hash and byte-length matches against attempt14 manifest |
| Revision2 seal | 159 bytes; SHA256 `390de71ec54fac0ff4d31d75ab4c46ab38806b5b0836b7d486961eb7a2557ace`; text agrees with manifest hash/length |

Inherited base `dd1ca17d55643718161143865fdda061a3645a30` and fullDiff `dbf2a50940848a9e72a32abcae34e223cff552c78e07061dde9d8129cdf6c88f` are recorded evidence, not a newly regenerated Git patch claim. Preservation does not equal business acceptance.

## Handoff

Fix R1/R2 in a separately authorized writer turn, preserve this sealed revision, and submit a new sealed revision for independent static review. No execution or C connection follows from this report. B key remains absent; C/runtime/business acceptance remain NOT_VALIDATED / NOT_ACCEPTED. Review allowlist covers only REPORT.md and findings.json, with an externally reported seal for the allowlist itself to avoid self-hash recursion. Destination remains unassigned; no transfer. STOP.
