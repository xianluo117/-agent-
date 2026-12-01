# attempt24-journal-repair — R23-1 minimal repair / STOP for same c41 review

Task pg-channel-20261116; requirement pg-foundation-20261115; session session-5a6fa776-c573-43c6-8dae-463872d35d4f. Full c41 attempt23 review REPORT.md and findings.json read, along with prior updater. REQUEST_CHANGES R23-1 is the sole repair scope; R22-1 remains closed at finite proposal scope. Current catalog checked: browser/ACL/modal not applicable; no applicable AGENTS found in workspace/checked ancestors. No C access/auth/agent/key/ACL, services, account tools, research, application changes or deployment. Sole writer, no delegation/jobs.

## Finding and chosen policy
The actual reviewed failure was COMMITTED canonical journal + NEW complete tree + journal.next=ROLLBACK after interrupted rollback intent write. Old stage_state validated next bytes but hid its presence, allowing check complete and upgrade idempotent success.

Choose simplest preserve/refuse policy: after exact backup/canonical journal validation, ANY journal.next is read with existing root-owner/type/mode/single-link/bounded checks. Unknown/truncated bytes refuse as before. Valid bytes now emit fixed PENDING_JOURNAL_NEXT_MANUAL_REVIEW_REQUIRED_PRESERVED and raise before returning stage state. Therefore operate check/upgrade/rollback/recover and restore cannot pass admission, print complete or mutate any state. No next is deleted, committed or adopted. Direct journal() also byte-validates then refuses an existing next instead of unlinking it. This covers an interrupted in-process journal write during failure recovery as well as subsequent invocations. Original primary failure remains preserved by existing exception handling.

Only production changes: stage_state pending refusal, journal existing-temp refusal, main approval marker strings A23->A24. All embedded public bytes/PINs/inline wrapper/receipts/authorized_keys remain exact attempt23 bytes. Fixed stage remains `/var/lib/pg-channel-a23-upgrade-20261116` so any real interrupted state is not bypassed by inventing a fresh stage. Root tree remains `/var/lib/pg-channel-a15-5a6fa776`.

## Interruption/admission table
| Observed state | check | upgrade / ordinary rollback / recover |
|---|---|---|
| Any canonical state + valid journal.next | nonzero pending/manual-review, no complete | all refuse before mutation; preserve next |
| Any canonical state + foreign/empty/truncated next | nonzero invalid temp | all refuse; preserve bytes |
| Stage partial/missing backups/foreign entries | nonzero validation failure | preserve/manual root review |
| ABSENT stage + exact OLD/no temps | complete | upgrade allowed only with approval; rollback no-op |
| COMMITTED + exact NEW/no temps | complete | upgrade no-op; separately approved exact rollback allowed |
| ROLLED_BACK + exact OLD/no temps | complete | rollback no-op; upgrade refuses retained stage |
| PREPARED/ROLLBACK + owned expected pair, no journal.next | partial/nonzero | only approved rollback --recover-partial retains prior behavior |
| Unknown canonical/tree/temp bytes or mode drift | nonzero | preserve/refuse |

No new recovery combos are admitted. Manual review means a separately approved exact intervention; no command here deletes journal.next. Even --recover-partial cannot override pending refusal. Pair atomicity remains per-file only; full transaction crash durability remains Linux-unvalidated. Old temp-free behavior unchanged. Stable /var/lib flock, root uid/gid and ancestors, exact owned tree/backups, nofollow reads and no arbitrary path/command policy retained.

## Executable review commands — NOT executed
Script delivered as new bundle, root must verify manifest and independently confirm actual old infrastructure receipt digest before any install. Required expected old receipt unchanged:
`86268a26e89cff4354e4bad71df2e0f8b880b0fd50f7a8868953c36063bfec39` (567 bytes), deterministic derivation not live-C observation. New tokens avoid treating an old A23 acknowledgement as A24 approval. No dynamic TOFU.
```
/usr/bin/python3 -I upgrade.py check --required-old-receipt-sha256 86268a26e89cff4354e4bad71df2e0f8b880b0fd50f7a8868953c36063bfec39
/usr/bin/python3 -I upgrade.py upgrade --required-old-receipt-sha256 86268a26e89cff4354e4bad71df2e0f8b880b0fd50f7a8868953c36063bfec39 --approved ROOT_APPROVED_A24_UPGRADE
/usr/bin/python3 -I upgrade.py check --required-old-receipt-sha256 86268a26e89cff4354e4bad71df2e0f8b880b0fd50f7a8868953c36063bfec39
/usr/bin/python3 -I upgrade.py rollback --required-old-receipt-sha256 86268a26e89cff4354e4bad71df2e0f8b880b0fd50f7a8868953c36063bfec39 --approved ROOT_APPROVED_A24_ROLLBACK
# Only approved temp-free PREPARED/ROLLBACK recovery, NEVER pending journal.next:
/usr/bin/python3 -I upgrade.py rollback --required-old-receipt-sha256 86268a26e89cff4354e4bad71df2e0f8b880b0fd50f7a8868953c36063bfec39 --approved ROOT_APPROVED_A24_ROLLBACK --recover-partial
```
These are future exact command forms, not authorization. Updater reads/writes only fixed root infrastructure and exact account metadata; no account/service/PAM/sshd/default/project changes. Existing inline discovery runs uid49371, fixed9 metadata candidates only, no file contents/listings/env/process dumps; identity/probe and unknown126 unchanged. B user evidence not Harness auth, no retry. R22 finite next content request remains separate root approval prerequisite, not enabled by this repair.

## Tests and limitations
Retained12 transaction/payload/dispatch mocks rerun. Added10 focused methods exercising ACTUAL AST-extracted stage_state + operate, and journal/restore, with ONLY infrastructure reads/paths and mutating primitives replaced: COMMITTED+ROLLBACK-next, ROLLED_BACK+next, PREPARED/ROLLBACK+next, foreign/truncated next, normal temp-free complete check/no-ops, direct journal refusal, restore refusal, backup mismatch. Every pending case tests check/upgrade/rollback/recover, asserts unchanged fake bytes, no mutation calls and no complete=true output. Subcases do not inflate method count. Thus no stubbed stage_state hides the finding. Existing high-level normal recovery tests remain mocks, not low-level Linux lock/rename/fsync tests. AST syntax and embedded public payload identity verified. UTF8 logs. No actual Linux/C runtime or crash acceptance claim.

Exact delta and AST change-scope proof included; public payload siblings copied unchanged. Original50 and all prior channel bundle/review bytes hash-verified; no edits to attempt23 or earlier. Base dd1ca17d55643718161143865fdda061a3645a30; inherited fullDiff dbf2a50940848a9e72a32abcae34e223cff552c78e07061dde9d8129cdf6c88f not regenerated. Public manifest enumerates actual paths/hash/bytes, no source/DB/env/private mirror, no transfer. Four states: REPAIR_PENDING_C41_REVIEW, USER_CHANNEL_EVIDENCE_ONLY, C_UPDATE_NOT_AUTHORIZED_NOT_RUN, BUSINESS_NOT_VALIDATED. STOP, no selfapproval.
