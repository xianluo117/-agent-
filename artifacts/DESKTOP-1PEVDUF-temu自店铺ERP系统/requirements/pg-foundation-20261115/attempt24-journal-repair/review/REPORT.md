# Independent review — attempt24-journal-repair

## Verdict: STATIC_ACCEPT — R23-1 CLOSED_STATIC

The minimal repair closes the confirmed hidden-journal-temp admission defect. No new confirmed blocker found in the reviewed delta. This is static implementation acceptance, not Linux crash-durability validation, deployment approval or C execution authorization.

## Scope and instructions

Catalog reviewed before actions: browser-skill and diagnose-windows-sandbox-acl do not match this task; neither invoked. No workspace AGENTS.md found; D:\AGENTS.md and D:\Code\AGENTS.md absent. Branch observed req/pg-foundation-20261115. Writer turn15 completion is requester-supplied, not independently observed process history.

Read actual updater logic/constants, exact repair.diff, complete candidate tests, report/interruption table, scope record, manifest and seal. Embedded public payloads were decoded via AST literal extraction and checked against their unchanged, previously inspected siblings; no encoded code was executed. Independent full-module AST and textual comparison against reviewed attempt23 established unchanged code outside the specified repair. Only this review's REPORT.md, findings.json and mirror-allowlist.json were written. No source/sealed-bundle edits, project content reads, C/SSH/auth/key/agent/ACL/account-tools/web/deploy operations, delegation or background jobs.

## R23-1 closure

**upgrade.py:94-112:** stage_state validates stage names, backups and canonical journal before inspecting journal.next. Invalid/empty/truncated contents fail at107; nonregular/symlink/hardlink/wrong-owner/mode/oversized objects fail in unchanged read_file. Valid next bytes now emit the fixed pending marker and raise at110-111 instead of returning an apparently complete canonical state. Earlier stage/canonical/backup failures also preserve and refuse rather than admit. Thus any existing journal.next prevents successful stage admission regardless of its value.

**174-204:** operate calls actual stage_state first, before tree/no-op/check-complete branches. The pending exception therefore blocks check, upgrade, ordinary rollback and --recover-partial before replacement or success reporting. In particular COMMITTED+NEW+ROLLBACK-next and ROLLED_BACK+OLD+next no longer return success. restore167-172 also rechecks stage_state before journal/replacement.

**132-140:** direct journal() no longer unlinks an existing next. Invalid bytes refuse; valid bytes emit pending marker and refuse. An existing temp is neither deleted nor committed/adopted. A new invocation with no next may create and atomically publish its own next as before; this is not deletion/reuse of a preexisting temp. If its own publication fails leaving a next, automatic restore also refuses and preserves it while the original error remains primary. This deliberately trades automatic recovery availability for exact manual review, as requested.

Existing channel temps `.a23-wrapper.next`/`.a23-receipt.next` retain their separate exact-known-byte handling; this repair concerns stage journal.next, not a prohibition on the old verified channel-temp handling. No manual cleanup command or hidden override was added.

## Tests actually exercise the repaired admission

Independently reran with existing C:\Windows\py.exe -3 -I -B:
- transaction_mock.py: **12/12 PASS**, exit0. Retained high-level transaction/payload/dispatch suite.
- pending_journal_mock.py: **10/10 PASS**, exit0. AST-extracts actual stage_state, operate, journal and restore; only infrastructure IO/paths and mutation primitives are mocked. stage_state is not stubbed.

Focused cases cover COMMITTED+ROLLBACK-next, ROLLED_BACK+next, PREPARED/ROLLBACK+next, unknown/empty/truncated next, temp-free complete/no-op states, direct journal refusal, restore refusal and backup mismatch. Pending operation cases exercise check/upgrade/rollback/recover, assert no complete=true, unchanged fake bytes and no mutation event. FakePath.unlink raises, so accidental deletion is not silently accepted. Invalid metadata object classes rely on unchanged read_file checks and static control flow; the suite does not simulate every Linux inode failure. Subcases do not inflate the22-method count.

The older12 tests still stub low-level state/IO functions and are not evidence of real lock/rename/fsync durability. Together with the new real-state-function mocks, they support R23-1 closure, not production acceptance. No real updater main/account/OS filesystem mutation was run.

## Exact scope, retained controls and interruption table

Independent AST comparison over every top-level node confirms only stage_state, journal and main differ. Exact unified diff reconstructed in memory matches the sealed1859-byte repair.diff. Manual inspection confirms main's sole edit is A23->A24 approval marker strings at216; all other approval, digest, root IDs/ancestors and lock checks are unchanged. All five embedded public payloads/PINs, wrapper and receipts/authorized_keys siblings are byte-identical to attempt23; AST parses pass.

Fixed stage remains `/var/lib/pg-channel-a23-upgrade-20261116` (line12), deliberately not renamed to bypass a pending attempt23 stage. Old receipt digest remains `86268a26e89cff4354e4bad71df2e0f8b880b0fd50f7a8868953c36063bfec39` and567 bytes. Commands REPORT30-35 preserve required confirmation and use ROOT_APPROVED_A24_UPGRADE/ROLLBACK. Root's actual C receipt confirmation is still absent here and required separately; no dynamic TOFU. Tokens acknowledge external approval, not confer it.

Interruption table REPORT12-24 accurately reflects preserve/refuse for any next; retained incomplete/foreign-stage refusal; normal ABSENT+OLD, COMMITTED+NEW and ROLLED_BACK+OLD temp-free cases; and only approved temp-free PREPARED/ROLLBACK partial recovery. No new recovery combination is admitted. Generic canonical/backup errors can precede the pending-specific marker, but still refuse without mutation. Old temp-free complete behavior remains unchanged.

Stable /var/lib advisory lock, exact account/locked-password and spwd checks, fixed infrastructure-only reads, bounded nofollow/single-link ownership checks, durable backups/new inode verification, per-file rather than pair atomicity and retained rollback stage remain prior reviewed controls. No root application/discovery reads were added. Inline discovery and identity/probe/deny behavior are unchanged. R22-1 remains closed only as the separate bounded future evidence proposal, not authorization for content/config reads.

Concurrency exclusion, possible partial-state manual recovery, actual fsync/rename behavior, active session transition and root-controlled deployment window remain external operational prerequisites. A pending journal now intentionally cannot be fixed even by --recover-partial; separate exact root intervention is required, not authorized by this report.

## Integrity

| Artifact/check | Bytes/count | SHA256/result |
|---|---:|---|
| Manifest | 7666 | 0778026f7e39bc9a9b31a76f9c4f07477020b10d0ba6478c7b059200e9311a0f |
| upgrade.py | 25196 | 52f078be72acccb3f5e0d73e80444f44831d0e4db744920b4e3190772687e34e |
| repair.diff | 1859 | 5909e5b35fdd4739d1e45f3ba6617f2bbf5708595265e66b8e9a900403f630e3 |
| Candidate entries | 16 | 16/16 SHA256+bytes match |
| Prior preserved files | 144 | 144/144 SHA256+bytes match |
| Source50 | 50 | 50/50 SHA256+bytes match |

All three requester-supplied seals match; manifest seal text agrees. Source baseline is the existing attempt14 manifest; no source copy or inherited fullDiff regeneration. No private/business content included in review mirror.

## STOP

STATIC_ACCEPT for repaired candidate; no required new code fix. Actual Linux/C runtime/crash acceptance remains NOT_VALIDATED; deployment and discovery NOT_RUN/NOT_AUTHORIZED by this review. Candidate bytes preserved. Review mirror only exact report/findings, destination unassigned, no transfer; allowlist seal external to avoid self-hash recursion. No active job, delegate or pending result. STOP.
