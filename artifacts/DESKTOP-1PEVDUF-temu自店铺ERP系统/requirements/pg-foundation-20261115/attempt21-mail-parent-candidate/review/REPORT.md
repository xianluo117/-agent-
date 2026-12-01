# Independent review — attempt21-mail-parent-candidate

## Verdict: STATIC_ACCEPT

No confirmed blocking defect found against the exact approved specification. Acceptance covers static implementation and isolated mocks only. It does not authorize C check/apply/rollback, staging/upload, authentication, or runtime/business acceptance. Writer turn11 normal completion and sealing are requester-supplied history, not independently observed process history.

## Scope and instructions

Catalog checked: neither browser-skill nor diagnose-windows-sandbox-acl applies; no skill invoked. No AGENTS.md found by workspace discovery or at D:\AGENTS.md / D:\Code\AGENTS.md. Branch observed req/pg-foundation-20261115. Read full provision.py (408 lines), wrapper, all three test files, manifest/seal, writer REPORT, delta.diff, delta-scope and status. Prior/source files were read for hashes and bounded local comparisons only.

Only this new review directory was written. No candidate/prior/source edits, C access, auth/agent/key/private-key/ACL attempts, research, real Linux/account tools or production module import/execution. All validation was synchronous; no subagents/background jobs started.

## Exact mail exception and mapping

- **provision.py:92-118:** root ownership is mandatory before branching. Writable `/var/mail` is admitted only when it is a real directory, gid8 and stat.S_IMODE exactly02775, with getgrnam('mail').gr_gid equal8. Modes0775/02777/03775, wrong uid/gid and wrong type refuse. KeyError/OSError lookup errors and GID mismatch fail closed. Unexpected lookup exceptions would also abort rather than admit the state.
- **107-118:** the exception is additive, not compulsory. A real root-owned `/var/mail` with no group/other write retains the prior strict branch; it does not require gid8,02775 or a mail lookup. This is intentional and matches the approved spec.
- **95-106:** `/var/spool/mail` must be a root-owned symlink whose literal target is exactly `../mail`. Absolute/reverse/alternative lexical links, two real directories and unknown mappings refuse. `/var/mail` is processed earlier as real, and `/var` and `/var/spool` have already passed strict checks. Under the disclosed non-hostile-parent concurrency assumption, this lexical link denotes the validated target inode. No arbitrary resolve/follow operation is added.
- **119-160:** parent dev/inode/mode/uid/gid/link target are rechecked within each snapshot; exception group resolution is repeated at snapshot end. Canonical parent inode deduplicates the leaf. Leaf access is lstat only; only FileNotFoundError is candidate absence, with parent revalidation. Other OSError, existing file/directory/dangling link, parent identity or mapping drift fail closed. The post-useradd snapshot must match the baseline.
- Mail code reads only `.gr_gid` from exact getgrnam('mail'); no gr_mem access or getgrall enumeration is added. The preexisting dedicated-account supplementary-group audit in accounts() still enumerates groups and is unchanged. Do not misconstrue the mail-specific restriction as removal of that separate audit.

## No mail trust transfer / concurrency limits

Writer REPORT18-21 explicitly states that mail-group members can create same-name leaves under02775, that snapshots do not protect against malicious mail-group concurrency or prove continuous absence, and that new artifacts cannot be attributed solely to useradd. These are material limits, not test-proven safety. A transient artifact could appear and disappear between observations. Root must manage any future controlled execution window; this review does not certify a hostile concurrent mail-writer environment.

The exception is confined to mail_snapshot. Channel trust remains the separately verified root-owned `/var/lib/pg-channel-a15-5a6fa776` tree, wrapper/authorized_keys/receipt; mail permissions do not relax trusted_parent, creation-parent, ownership/mode checks or provide a channel capability. No mail content read/hash/create/delete or automatic cleanup is introduced. Observed artifacts stop for root review even if empty; they may be from another writer.

## Retained controls

Independent whole-module AST comparison against attempt20 found exactly one changed top-level node: mail_snapshot. All other top-level statements and functions are structurally identical, not merely similarly described in a report.

Accordingly exact argv allowlist and bounded sanitized diagnostics (30-80), fixed system UID/GID49371/no-K/no-F, locked password and account checks (224-243), approval/channel-config gates (327-331), root inode/full-tree checks, receipt schema, check/collision and rollback retain their prior behavior. Mail precheck at348 precedes mutation at360 and account tools at370/373. useradd_with_mail_postcheck162-180 retains finally observation and primary-error preservation, including secondary logging failure. spwd/key prerequisites remain fail-closed. Wrapper/public bytes remain unchanged.

Receipt revision3 is a precise state receipt, not proof of attempt21 deployment; matching equivalent old state is not a new-deployment attestation. Crash/manual recovery, noncooperating root concurrency and unbounded total subprocess-drain time remain disclosed limits. Approval token/config acknowledgement is not actual root authorization or proof of PAM compatibility. Locked ! may prevent public-key login.

## Independent validation and accurate coverage

Ran existing C:\Windows\py.exe with -3 -I -B after inspecting test code:
- Candidate static_unit.py: **14 PASS**, exit0.
- Candidate mail_unit.py: **26 PASS**, exit0.
- Candidate main_integration_mock.py: **5 PASS**, exit0.
- Both production scripts AST parse PASS; no production import/execution.
- Whole-module AST delta PASS: only mail_snapshot changed.
- Recomputed textual unified diff in memory for provision, mail tests and copied integration runner: exact match to sealed delta.diff. Static test bytes unchanged from attempt20.

Total45 candidate methods; subtests are not additional methods. Writer's old32 regression results are preserved evidence, not another independent rerun by this reviewer or 77 unique cases. Candidate mail tests cover the exact exception and gr_mem-access trap, wrong uid/gid/modes/paths, lookup failure/mismatch/drift, strict755 acceptance, alias narrowing/owner/dedup, collisions and pre/post metadata drift. Integration tests use actual AST main/run/postcheck but replace mail_snapshot and OS/filesystem/Popen; mail_snapshot behavior is separately exercised with fake metadata. These are complementary mocks, not an end-to-end real-OS security proof. The writer report/delta accurately distinguish these scopes and the stdout-only integration runner adaptation.

No actual installed Debian high-UID system-user/mail-spool, NSS/PAM/SSH or C permission behavior was verified. Prior A observations remain relayed historical evidence; no fresh external fact or research is asserted or requested.

## Exact-byte integrity

| Item | Bytes | SHA256 / result |
|---|---:|---|
| Candidate manifest | 8438 | 294bd6606e0693f77f4b78c59f7ed83e888738baf8ac6972eccd6684e09685b8 |
| provision.py | 18354 | dfc05faa23120ebecb44cec6be50619a66597b5f09bbae45143909a70bf964b1 |
| delta.diff | 9871 | 9967575ff04f44ecc44888f8017dcf13620654ddfbf5f300f6a72492da057398 |
| Candidate entries | 17 entries | 17/17 SHA256+bytes match |
| Prior preservation | 81 files | 81/81 SHA256+bytes match |
| Source50 | 50 files | 50/50 SHA256+bytes match |
| attempt14 source manifest | 11487 | 2a3a724e485bc00409acea22da741ad56bfc8b7650d7babbc51643995d6d07e1 |

All three requester-supplied digests/lengths match, as does candidate seal text. No raw inherited fullDiff regeneration. Source/private/business content is not included in review mirror output.

## Handoff / STOP

STATIC_ACCEPT only; no required candidate edit. Separate root read/approval, exact staging/window, host trust and channel-only configuration prerequisites remain before any C operation. Runtime/business NOT_VALIDATED/NOT_ACCEPTED. Only REPORT.md and findings.json are review mirror entries; allowlist seal reported externally to avoid recursion. Destination unassigned, no transfer. No active job or pending result. STOP.
