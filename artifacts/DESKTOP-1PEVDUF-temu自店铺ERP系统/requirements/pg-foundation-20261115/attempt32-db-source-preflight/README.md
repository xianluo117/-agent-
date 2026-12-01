# attempt32 installable candidate — NOT installed, review first

Public deploy script: `scripts/upgrade.py` (embedded verified payloads). Review decoded wrapper/receipts beside it against manifest. Root must separately approve installation after c41 review; implementation approval is not installation approval. No account/service/sshd/PAM changes. Existing account49371 and key unchanged.

OLD receipt required: `894424a45d9e1736812017df1358c8ae31bc73311a46a575ed91e075717b7e5a`.
NEW stage: `/var/lib/pg-channel-a32-upgrade-20261116`, must be absent for fresh upgrade. Do not overwrite/remove/reuse a23 stage. The updater checks exact old channel state and refuses collisions/pending journal. Updater backup files remain root-only0700 stage/0600 files. Installed wrapper0755, receipt0600, existing key0644 unchanged.

## Future root-approved infrastructure commands (NOT executed)
Use existing root authority in separately approved public-package staging, not the project. No sudo or business reads.
```text
/usr/bin/python3 -I upgrade.py check --required-old-receipt-sha256 894424a45d9e1736812017df1358c8ae31bc73311a46a575ed91e075717b7e5a
/usr/bin/python3 -I upgrade.py upgrade --required-old-receipt-sha256 894424a45d9e1736812017df1358c8ae31bc73311a46a575ed91e075717b7e5a --approved ROOT_APPROVED_A32_UPGRADE
/usr/bin/python3 -I upgrade.py check --required-old-receipt-sha256 894424a45d9e1736812017df1358c8ae31bc73311a46a575ed91e075717b7e5a
/usr/bin/python3 -I upgrade.py rollback --required-old-receipt-sha256 894424a45d9e1736812017df1358c8ae31bc73311a46a575ed91e075717b7e5a --approved ROOT_APPROVED_A32_ROLLBACK
```
Rollback restores exactly attempt24 installed wrapper+receipt, not older identity/probe-only version. `--recover-partial` is separately root-approved for exact PREPARED/ROLLBACK states only; any journal.next/foreign or partial unrecognized bytes refuse and preserve. No automatic removal of old stages or production files.

## Once installed AND root approves user execution: B PowerShell once only
The currently installed version does NOT yet accept this new command. Do not run it before upgrade approval/completion.
```powershell
& 'C:\Program Files\OpenSSH\ssh.exe' -F 'D:\Code\temuproductanlay-pg-foundation-20261115\artifacts\requirements\pg-foundation-20261115\attempt21-mail-parent-candidate\interactive\B-C.ssh-config' temu-c-channel db-source-preflight
$PreflightExit = $LASTEXITCODE
Write-Output "db-source-preflight exit=$PreflightExit"
```
No args/stdin/path override. User interactive execution only; no retry of denied Harness agent. Exit0 means metadata observation, not a backup/consistent state/free-space adequacy verdict. Exit2 JSON UNKNOWN => stop and report; exit124 => timeout; exit126 => denied/not installed; exit255 => transport/auth unresolved. No auto retry or permissions changes. Keep failed results for root review.

Source main+WAL+SHM only, directory filesystem statvfs. Source backup placement and B destination capacity not measured. Proposed B backup root `D:\TemuData\pg-foundation-20261115`, `original/<snapshot-id>`, `work/<run-id>`, `evidence/<run-id>`; no creation or inspection now. Image bytes excluded, entire DB image/manual relation rows preserved. Nonimage imports only on separate proven contract need. Export/transfer/SQLite backup API require separate approval.
