# attempt32 C channel infrastructure installation

## Result
Root-approved single infrastructure upgrade completed. This is not a business deployment or DB backup. No root db-source-preflight, /www access, DB/env read, export, service change, authentication retry, rollback or recovery occurred.

## Preconditions observed
- SSH StrictHostKeyChecking=yes, BatchMode=yes via existing A c-linux config. hostname kvm17711.
- ED25519 SHA256:Cbhc+QW4gHjXVDu2Di+fL9S9ajGVV36LUurWPdpZCP0 matched.
- Effective UID/GID 0/0; /, /var, /var/lib root-owned real safe directories.
- No UID49371 processes observed from /proc entry-owner metadata; no cmdline/env inspected.
- Transaction /var/lib/pg-channel-a32-upgrade-20261116 absent. Dedicated delivery /var/lib/pg-channel-a32-delivery-20261116-2112 absent before creation.
- OLD wrapper 7522 bytes SHA256 50a379a28ae82501e3d8890c44f57131ab0ce431b21d28edbb6ebbe633db12a4 mode0755 root:root.
- OLD receipt 569 bytes SHA256 894424a45d9e1736812017df1358c8ae31bc73311a46a575ed91e075717b7e5a mode0600 root:root.
- authorized_keys 266 bytes SHA256 714b1f186601250ea46e32b3623347320bf24ccb3412081de3e7d31c488e4730 mode0644 root:root, unchanged.

## Delivery
Created only new /var/lib/pg-channel-a32-delivery-20261116-2112 root:root0700. Native scp uploaded only reviewed upgrade.py. Verified remote 42429 bytes SHA256 cde305e4e4c9ad22f1a8e8c87d5c5706ccbe5dad720b294e3ca642a3c0e0290b; file0600.

## Exact commands and return evidence
```text
/usr/bin/python3 -I /var/lib/pg-channel-a32-delivery-20261116-2112/upgrade.py check --required-old-receipt-sha256 894424a45d9e1736812017df1358c8ae31bc73311a46a575ed91e075717b7e5a
{"journal":"ABSENT","wrapper":"OLD","receipt":"OLD","temporaryFiles":false,"complete":true}
CHECKED_CHECK

/usr/bin/python3 -I /var/lib/pg-channel-a32-delivery-20261116-2112/upgrade.py upgrade --required-old-receipt-sha256 894424a45d9e1736812017df1358c8ae31bc73311a46a575ed91e075717b7e5a --approved ROOT_APPROVED_A32_UPGRADE
CHECKED_UPGRADE

/usr/bin/python3 -I /var/lib/pg-channel-a32-delivery-20261116-2112/upgrade.py check --required-old-receipt-sha256 894424a45d9e1736812017df1358c8ae31bc73311a46a575ed91e075717b7e5a
{"journal":"COMMITTED","wrapper":"NEW","receipt":"NEW","temporaryFiles":false,"complete":true}
CHECKED_CHECK
```
All operations exit0, at most one upgrade invocation. Python emitted only the known spwd DeprecationWarning (removed in Python3.13); current call completed. Existing a23 stage was not touched.

## Post-install exact readback
- NEW wrapper 13772 bytes SHA256 3ac7f1a85066613067a2411b78ec3c18347d4d040585d8853f9e0a2f9237c4b6 mode0755 root:root regular single-link.
- NEW receipt 570 bytes SHA256 58a4cdc6e079ae851d953795d207c0070ebbc2ef06f784c7849f5b316dcb4d6c mode0600 root:root regular single-link.
- authorized_keys hash/bytes/mode unchanged as above.

## Pending user non-root command (not executed here)
```powershell
& 'C:\Program Files\OpenSSH\ssh.exe' -F 'D:\Code\temuproductanlay-pg-foundation-20261115\artifacts\requirements\pg-foundation-20261115\attempt21-mail-parent-candidate\interactive\B-C.ssh-config' temu-c-channel db-source-preflight; $PreflightExit = $LASTEXITCODE; Write-Output "db-source-preflight exit=$PreflightExit"
```
This observes only fixed MAIN/WAL/SHM metadata and fixed source-filesystem space/inodes, no file contents. Actual O_PATH/fstatvfs, user invocation, source metadata and capacity are unrun. No repeated key/probe required. On nonzero preserve JSON and exit code; do not retry or alter permissions.

## Registration
Feishu session row12 G12:S12 updated and read back ok:true, revision210. State explicitly distinguishes completed channel installation from unrun user metadata command and unperformed business backup.

## Jobs
pwsh-ed744c343f6d4380 precheck exit0 collected; pwsh-73de4629b8c0421d delivery exit0 collected; pwsh-cfd3eee038cd4604 check/one-upgrade/check exit0 collected. Post-pin call synchronous exit0. No active job.
