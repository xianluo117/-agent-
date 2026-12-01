# Independent review — attempt19-reviewed-candidate

**Verdict: STATIC_ACCEPT, limited to the sealed, creation-disabled candidate.** No actionable blocking defect identified in this scope. This is not runtime/business acceptance, approval to apply or rollback, or permission for a C connection. Do not remove either creation guard. Any enabled implementation requires a new reviewed/sealed artifact and separate root authorization.

## Basis and boundaries

Writer session5a6 turn7 STOP exit0 is supplied by the requester, not process history independently observed here. Working directory and branch confirmed: `D:\Code\temuproductanlay-pg-foundation-20261115`, `req/pg-foundation-20261115`. Skill catalog checked first: neither browser-skill nor diagnose-windows-sandbox-acl matches this static task. No skill loaded, no ACL diagnostic/repair. No AGENTS.md found in workspace or checked D:\ and D:\Code ancestors.

Independently read all 311 lines of scripts/provision.py, full wrapper and tests, REVIEW.md, status, A-installed evidence, preservation inventory and manifest/seal. Reviewed implementation rather than accepting the writer's report alone. Existing writer syntax/unit evidence could not be displayed by the UTF-8 read tool (reported binary); their raw hashes/lengths verified, and tests/parsing were independently rerun instead. No attempt to infer their text from their filename alone.

Only this review directory was written. No candidate/prior bundle/source edits, account utilities, production script import/main execution, C access, web search, key/agent/SSH retry, ACL/preset/global mutation, private access or mirror transfer. Local AST-selected mocks are explicitly distinguished from production execution.

## Verified static findings

### Exact candidate argv and system semantics

`provision.py:30-35` constructs only the fixed useradd argv with --system, explicit UID49371, named fixed primary group, --no-create-home, --no-user-group, --no-log-init, fixed home/shell/comment, and locked password `!`. There are no -K/--key entries, no CREATE_MAIL_SPOOL or SUB_* overrides, and no -F/--add-subids-for-system. Group creation remains exact GID49371 at 54/273; accounts() checks that name/ID pairing at 127-146. This does not auto-select a low system UID or change wrapper identity.

The sealed installed-evidence relay supports system-mode no-automatic-subid semantics without -F. Explicit high UID compatibility, default system password aging, actual mail-spool behavior and PAM compatibility are not proven by argv or mocks. The high-UID binary warning string is auxiliary evidence only. Absence of -K corrects the configuration-domain mismatch without asserting the suppressed historical exit3 stderr has been recovered or that zero SUB_* overrides caused it.

### Main and runner creation hard-disabled

`main():230-234` performs identity/approval checks then unconditionally refuses apply, before filesystem inspection/creation or account tools, even with both flags. `run():53-59` first enforces exact argv membership, then rejects useradd/groupadd before Popen. `useradd_argv()` returns data only. There is no CLI/environment enable switch. The unreachable apply body is not permission to invoke helpers manually. Arbitrary root code edits/import calls are outside this guard's threat model, as documented.

Check and rollback remain implemented; **rollback is not hard-disabled**. Exact approval token and state gates still apply, but a token is not human authorization. This review did not run either operation and does not authorize rollback. Creation-disabled is not a claim that all mutation helpers are disabled.

### Bounded diagnostics

`run():60-83` uses an allowlisted basename and sanitized numeric exit, fixed classifier labels, and boolean truncation indicator. Reads are 256 bytes, retained prefix at most4096 bytes; safe_diagnostic at 37-51 emits fixed labels only, not raw stderr, argv or secrets. stdout is discarded; OSError details are redacted. Nonzero status raises; success stderr produces a bounded NOTICE. No subprocess shell. Retained-memory/output bounds are valid; total drain duration is deliberately not bounded, so a hung child/pipe can block. This disclosed liveness limit is not a blocker for the disabled creation candidate and no automatic kill is introduced.

### Ownership, collisions and rollback

`94-121,192-221,230,237` retain EUID/EGID0, trusted/nonzero-setgid-parent rejection, new-inode0:0 checks, O_EXCL/O_NOFOLLOW and exact modes despite umask. Dormant apply verifies the full filesystem before both creation calls (269-276). Root/.ssh0755, wrapper0755, authorized_keys0644, receipt0600 retained.

`127-146,171-190` enforce name/UID/GID/home/shell/comment, supplementary-group and locked-password checks; exact receipt, content/mode/type/link and unexpected-path checks refuse drift. Missing key or spwd fails closed before mutation. `280-305` removes only fixed channel objects/account/group after validation and dedicated-process checks, with no recursive rm, userdel-r, process killing or automatic mailbox deletion. Partial apply is not automatically resumed. Crash/receipt loss and unexpected errors can require manual review; advisory locking coordinates cooperating invocations only. No guarantee against hostile concurrent root mutation or byte-for-byte restoration of global account databases is asserted.

Receipt schema remains revision3 intentionally (`161-168`, REVIEW.md37); it is a state ownership/content receipt, not an attempt19 deployment attestation. Exact identical retained state may match it; this must not be described as proof that attempt19 created that state. Any future enablement still requires fresh approved state/staging review. Wrapper bytes unchanged: strict argv/UID/GID/groups and exact identity/probe only; no new business capability.

## Installed A provenance and external limit

`evidence/A-installed-evidence.json:2` explicitly attributes observations to A root's approved installed-C read-only inspection relayed in the human handoff, not B access. This reviewer received that relay as a sealed candidate record, not raw installed man pages, package evidence or an independently observed C session. Its attribution is internally clear; the original relay's verbatim fidelity and current C state are not independently authenticated here.

Recorded observations: Debian passwd1:4.13+dfsg1-1+deb12u2; -K overrides login.defs; CREATE_MAIL_SPOOL belongs to /etc/default/useradd; the commented default is not active no; system mode no subids without -F; high-UID warning string not runtime proof. A-observed rollback exit0/absent/stage-retained is likewise a relayed historical claim, not a new reviewer verification. No fresh C read is needed or authorized for this static verdict.

The remaining new external acceptance fact is actual installed system-account behavior with pinned49371, especially mailbox creation/absence. REVIEW.md41-46 correctly makes the monitor future-only: root must approve configured canonical mail directory/aliases and finite exact paths, pre-absence/collision metadata and post-metadata observations. No recursive search/mail contents, no automatic cleanup. Unknown/nonempty/drifted objects are preserved; potential empty-spool cleanup requires its own exact inode/dev/ownership/link/size/parent/concurrency review and authorization. Existing rollback does not remove spools. Monitor implementation and approval are prerequisites to a future controlled apply, not missing runtime results to fabricate now. No further web research demanded or performed.

## Independent validation evidence

- Candidate manifest: **5089 bytes**, SHA256 `85a8e73fc62e4e33d59654de92fa593c70a67f92a4fc03d432dff37fde2a6e4f`; supplied seal and seal text match.
- provision.py: **14610 bytes**, SHA256 `c6288dcfea31051f6620f5c8061595fdb77a90d83f8fe82b419557612dd3a2fc`; supplied match.
- Exact candidate manifest entries: **10/10** hashes and lengths match.
- preservation-before inventory: **28/28** hashes/lengths match (revision3, attempt16 and seven-file partial attempt18). Attempt18 was not retroactively sealed.
- Prior revision3 and attempt16 manifest entries additionally verified: **7/7 each**. Their manifest hashes are anchored by the preserved inventory.
- Original50: **50/50** hashes/lengths match attempt14 manifest; manifest **11487 bytes**, SHA256 `2a3a724e485bc00409acea22da741ad56bfc8b7650d7babbc51643995d6d07e1`. Inherited fullDiff was not regenerated.
- Public key present at scripts/PUBLICkey.pub: **102 bytes**, SHA256 `16f23a656e32365893acb9d97f2bd5fc955fadaa8981c15225a905f4297fc94b`, unchanged against attempt16. No key utility/fingerprint operation; prior absent-key states do not describe this later bundle. Agent loaded/blocked statements remain historical reports, not tested here.
- Independently ran inspected tests via existing `C:\Windows\py.exe -3 -I -B .../tests/static_unit.py`: **14 tests PASS**, exit0. Test code AST-extracts selected functions and injects fake Popen; main test uses fake parser/root check/import trap. No real account process is spawned. Diagnostic success/failure tests use allowed deletion argv with fake data and do not exercise real useradd.
- AST parse of provision.py and restricted-wrapper.py: **PASS**, no production import/execution. Initial `Get-Command python` lookup failed because python was absent from PATH; existing py.exe launcher was then used successfully. No installation or confinement workaround.

Review findings.json preserves these results and limitations. No real account creation occurred in this review. Runtime/business NOT_VALIDATED/NOT_ACCEPTED. Preserve both guards and immutable candidate; future root decision alone is not an in-place edit instruction. Review mirror destination unassigned, no transfer. **STOP.**
