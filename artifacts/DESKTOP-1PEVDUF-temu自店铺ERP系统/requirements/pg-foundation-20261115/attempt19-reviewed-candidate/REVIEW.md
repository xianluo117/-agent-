# attempt19-reviewed-candidate — STATIC DELIVERY / APPLY DISABLED

Task pg-channel-20261116; requirement pg-foundation-20261115; branch req/pg-foundation-20261115; B DESKTOP-1PEVDUF; session session-5a6fa776-c573-43c6-8dae-463872d35d4f. Name means candidate FOR review, not review acceptance. STOP for independent review; root then decides controlled future apply. No selfapproval.

## Scope and preservation
Read attempt18 script, tests and report before editing. Attempt18 stopped before seal; its seven existing files are preserved byte-for-byte as an immutable PARTIAL record, not retroactively completed/sealed. Revision3 and attempt16 remain unchanged. Original50 source hashes/lengths verified. No applicable AGENTS found in workspace/checked ancestors; catalog skills reviewed, none matches static AST/mock editing. No web search, C connection/upload/apply, SSH/agent retry, private access, ACL/key/preset/policy/global/source/production change. B key remains user-reported loaded; Harness agent blocked, no retry.

## A-observed installed evidence supersedes attempt18 research gap
A root approved read-only evidence, relayed in this handoff, is recorded in evidence/A-installed-evidence.json. This is A-observed evidence, not a user guess or B observation:
- Debian passwd1:4.13+dfsg1-1+deb12u2 supports --key/-K. Installed man205-213: -K overrides /etc/login.defs.
- Installed man534-536: CREATE_MAIL_SPOOL belongs to /etc/default/useradd. Exact login.defs lookup has zero matching CREATE_MAIL_SPOOL keys. /etc/default/useradd36 is only commented `#CREATE_MAIL_SPOOL=no`, NOT active no.
- Installed man307-334: --system does not automatically create home and does not allocate subordinate IDs unless -F.
- Installed binary's high-UID string says warning; AUXILIARY, not runtime proof.
- SUB_UID_COUNT/GID_COUNT are known settings (default65536), not unknown keys. Do not blame zero overrides as proven cause.

Historical useradd exit3 stderr was suppressed. The wrong configuration namespace of CREATE_MAIL_SPOOL passed through -K is now established by installed documentation, but exact original runtime stderr is not recovered. No retry to prove historical failure. A root verified original rollback exit0; account/group/UID/GID49371 absent, exact tree gone, original stage retained. No new C observation by B.

## Corrected candidate argv
```
/usr/sbin/useradd --system --uid 49371 --gid pgb_a15_5a6fa776 \
  --no-create-home --no-user-group --no-log-init \
  --home-dir /var/lib/pg-channel-a15-5a6fa776 \
  --shell /var/lib/pg-channel-a15-5a6fa776/restricted-wrapper \
  --comment pg-channel-20261116-attempt15-5a6fa776 \
  --password '!' pgb_a15_5a6fa776
```
No --key/-K at all, no SUB_* overrides, no CREATE_MAIL_SPOOL override, no -F/--add-subids-for-system. Existing group creation remains fixed GID49371, so named --gid binds to the verified pinned group. Account, UID/GID49371, shell/home/comment, locked password!, no-home/no-group/no-log-init unchanged. --system provides installed documented no-subids semantics without global login.defs edits or alternate tools. Explicit UID preserves identity instead of auto-selecting a system-range ID. System mode also affects default password aging, which root reviews with the locked-account/PAM policy. Do not promise public-key login success or conclude highUID acceptance from a string alone.

The sole remaining NEW external acceptance fact for this repair is actual installed system-account behavior with pinned UID/GID49371, especially mail-spool creation/absence. Installed documentation supports the candidate; AST/mocks do NOT execute real useradd. Existing authorization/host trust/sshd/PAM gates remain prerequisites, not newly claimed acceptance results.

## Disabled entrypoints and diagnostics
main() refuses apply before filesystem/account operations even with both approval flags. run() additionally refuses exact useradd/groupadd calls before Popen, preventing direct invocation through that helper from bypassing disabled apply. No CLI flag, environment variable or enabled alternative create entrypoint is supplied. useradd_argv() only constructs data. Mutation helpers remain implementation internals, not a security boundary against arbitrary Python code execution; no program can constrain a root caller editing/importing arbitrary code. Root decision must lead to a NEW reviewed/sealed enablement artifact, not an ad-hoc in-place gate deletion.

Exact tool allowlist retained for candidate construction and approved check/rollback implementation. No generic shell. run() retains bounded sanitized known-safe diagnostics: 256-byte reads, maximum4096-byte memory prefix, no raw stderr/argv/credentials printed or persisted. Fixed labels only, numeric exit, allowlisted tool basename, truncation flag; unknown text redacted, OSError redacted. Total drain time is not bounded; no automatic kill/timeout introduced. Tests inject fake Popen, so no denied process boundary is triggered. Nonzero code propagates as sanitized RuntimeError; success warning is a bounded NOTICE. Direct creation remains disabled, not tested against real C.

## Exact deploy inputs and unchanged controls
Under `scripts/`, provision.py, unchanged restricted-wrapper.py and real unchanged PUBLICkey.pub are siblings for HERE. Wrapper SHA256 4d54d026498da63d64796874ad3165b696fd9d928ee90fbc0e5ffdd09ffe1a5b. Public fingerprint inherited verified attempt16 evidence SHA256:o6WOIZEOEZmDiV30GLvHbTTA0ESdX3U6x8nrSAqgFgo; no key operation now. Public and wrapper bytes compared to attempt16. Receipt revision3/content schema remains unchanged; do not silently adopt foreign or drifted state.

Root effective UID/GID0, trusted parents/no nonzero-GID setgid inheritance, per-new-inode0:0 checks and complete filesystem verification before account operations retained. Home/.ssh root:root0755, public authorized_keys0644, wrapper0755, receipt0600. Collision fail-closed, partial apply not silently resumed, absent check/rollback no-op. spwd missing on Python3.13 fails closed, no installs/alternate tools. Advisory lock only coordinates cooperating runs; no concurrent unrelated root changes allowed.

## Root-only future mail-path acceptance plan — NOT IMPLEMENTED/EXECUTED
Do not assume a commented default suppresses mail. Before root authorizes a NEW enabled artifact, review exact configured mail directory and approve finite paths for this account only. Proposed candidates for root confirmation are `/var/mail/pgb_a15_5a6fa776` and `/var/spool/mail/pgb_a15_5a6fa776`; one may alias the other. These are NOT current authorization. Root must approve actual canonical directory/alias mapping and a bounded exact metadata-only check; no recursive scan or mailbox contents. If configured location differs, STOP for exact path approval rather than search.

Before controlled future apply, lstat only each approved exact mailbox path, approved containing directory/alias metadata and collision status. Existing mailbox/file/symlink/directory at either logical name => fail closed/preserve; do not overwrite/delete. Record absence, canonical resolution and metadata-only baseline. After a separately approved future apply, observe only those same approved exact paths: absent or newly-created inode type/uid/gid/mode/linkcount/size. No business/mail content read, hash or export. Unexpected object or nonempty mailbox => stop and retain for root decision, do not read/delete it.

Original and candidate rollback do NOT automatically remove mail spools (no userdel-r). If a new empty regular spool appears, only a separately root-reviewed exact cleanup may remove it after verifying pre-absence, same observed inode/dev, expected ownership, no symlink/hardlink, size0, trusted parent and no concurrent mutation. Prefer no creation; never silently append cleanup commands to this candidate. A preexisting/nonempty/drifted/unknown object is preserved. No global default modification, service stop, or arbitrary mail deletion. This bounded acceptance/rollback extension requires independent review and root approval before execution; absence of that plan's approval blocks controlled future apply.

## Root review and later decision
1. Independently review installed evidence attribution, zero -K argv, fixed IDs, disabled main AND runner, diagnostics and tests. No selfapproval.
2. Root decides whether controlled future acceptance of the single system/mailspool behavior fact is authorized, with exact finite mail paths/monitor/rollback plan above. No production retry now.
3. Preserve original retained stage. Any later enabled revision gets a new approved root-owned non-project staging directory with the three sibling inputs and verified manifest hashes. No recursive worktree transfer.
4. Existing A root identity only; no sudo/sharedroot/keycopy/forwarding. Existing Python/spwd/account tools only. Channel-only effective sshd/PAM precheck still requires approved active binary/config and B source/Match identity; ! can deny pubkey. No unlock/config edit/reload/install.
5. C supplied 94.249.174.107:2243/kvm17711; independently verify raw ED25519 host key SHA256:Cbhc+QW4gHjXVDu2Di+fL9S9ajGVV36LUurWPdpZCP0 before later connection. No autoaccept. Project /www/wwwroot/temuproductanlay is not accessed.

Command forms for review, NOT execution instructions this turn:
```
/usr/bin/python3 -I provision.py check
/usr/bin/python3 -I provision.py apply --approved LEAD-REVIEWED-EXACT-BUNDLE --channel-config-reviewed
# apply ALWAYS REFUSED in this sealed attempt19 candidate.
/usr/bin/python3 -I provision.py rollback --approved LEAD-REVIEWED-EXACT-BUNDLE
```
Check reads dedicated account/channel metadata only. Rollback requires approval, exact owned state/receipt, no unexpected paths/modes/content/identities or active dedicated processes; removes fixed channel files and dedicated account/group only. No recursive rm/userdel-r/kill/service stop/mail removal. Root has already verified original rollback absent; no additional cleanup requested. Account utility audit/backups remain; no byte-identical global-state restoration claim.

Future enabled apply impact would be new dedicated channel files plus system account/group/shadow/audit changes and the explicitly reviewed mail-spool possibility; no project chmod/chown, source/DB/env/business read/export/write, install/global modifications. Wrapper only exact identity/probe; arbitrary commands, write, shell, forwarding, PTY, SFTP refused. Future data paths need separate exact approval and wrapper review. This is not a data channel or business acceptance.

## Tests and four states
14 distinct unittest methods (subtests do not inflate count), AST-selected pure functions/fake process objects only. Includes exact pinned argv; all -K/--key absent; no-F; success; sanitized exit3; unknown/control redaction;4096-byte bound; warning; altered/disallowed argv; mocked launch error; groupdel allowlist; direct useradd/groupadd denial; mocked apply with approval flags denied BEFORE import/IO. Mocked main uses fake parser/root-check and import trap, never real account/FS operations. No real useradd, no Linux runtime/SSH/mail-spool test. Python AST syntax checks only for production files.

States: (1) static candidate ready for independent review, apply disabled; (2) B public input unchanged/user key loaded by report/agent blocked no retry; (3) A-observed original rollback absent/stage retained, no new C action; (4) business/runtime NOT_VALIDATED/NOT_ACCEPTED, Q2 stopped.

Base dd1ca17d55643718161143865fdda061a3645a30; inherited fullDiff dbf2a50940848a9e72a32abcae34e223cff552c78e07061dde9d8129cdf6c88f, not regenerated. Public-only exact manifest paths/hashes/bytes; no source, patch, private, DB/env material. Destination unassigned; no mirror transfer. Seal separately avoids recursion. STOP after complete tests/hash seal for independent reviewer then root decision.
