# attempt24 C infrastructure update — actual execution

Approved by lead message: one exact check/upgrade/check, no business reads/root discovery/rollback/recover/retry. Native ssh.exe using existing C-linux config, BatchMode=yes, StrictHostKeyChecking=yes. C hostname kvm17711 root uid/gid0 verified; /,/var,/var/lib real root0:0 directories not group/other writable or setgid. Dedicated account49371 exact home/shell/gecos/group checks passed, no process owned49371. Exact channel tree and .ssh entries and permissions verified.

## Precheck
Actual C receipt: SHA25686268a26e89cff4354e4bad71df2e0f8b880b0fd50f7a8868953c36063bfec39/567 bytes/mode0600/root0:0; old wrapper4d54d026498da63d64796874ad3165b696fd9d928ee90fbc0e5ffdd09ffe1a5b/831/mode0755; authorized_keys714b1f186601250ea46e32b3623347320bf24ccb3412081de3e7d31c488e4730/266/mode0644. Single-link regular files, nofollow reads. Transaction stage /var/lib/pg-channel-a23-upgrade-20261116 ABSENT, delivery /var/lib/pg-channel-a24-delivery-20261116-1513 ABSENT.

First inline -c SSH transport lost quotes and bash returned syntax error exit2 BEFORE Python execution/mutation. Corrected to Python stdin; read-only precheck exit0. No approval/boundary bypass or mutation retry.

## Delivery
Created only separate /var/lib/pg-channel-a24-delivery-20261116-1513 root0:0 mode0700 after ancestor/absence recheck. Uploaded only reviewed upgrade.py via native scp.exe, exit0; C file root0:0 regular single-link not group/other writable, SHA25652f078be72acccb3f5e0d73e80444f44831d0e4db744920b4e3190772687e34e/25196 independently matched. Transaction stage absent rechecked.

## Commands and actual result
Prefix /usr/bin/python3 -I /var/lib/pg-channel-a24-delivery-20261116-1513/upgrade.py. Every command supplied --required-old-receipt-sha256 86268a26e89cff4354e4bad71df2e0f8b880b0fd50f7a8868953c36063bfec39.
1. check exit0: journal ABSENT, wrapper OLD, receipt OLD, temporaryFiles false, complete true; CHECKED_CHECK.
2. upgrade --approved ROOT_APPROVED_A24_UPGRADE invoked ONCE exit0: CHECKED_UPGRADE.
3. check exit0: journal COMMITTED, wrapper NEW, receipt NEW, temporaryFiles false, complete true; CHECKED_CHECK.
Three spwd DeprecationWarning messages were emitted (Python3.13 removal notice), not failures. No secret/shadow output.

## Independent postcheck
Native SSH Python metadata/hash-only check exit0:
- restricted-wrapper SHA25650a379a28ae82501e3d8890c44f57131ab0ce431b21d28edbb6ebbe633db12a4/7522, root0:0 mode0755 single-link regular.
- receipt.json SHA256894424a45d9e1736812017df1358c8ae31bc73311a46a575ed91e075717b7e5a/569, root0:0 mode0600 single-link regular.
- .ssh/authorized_keys unchanged SHA256714b1f186601250ea46e32b3623347320bf24ccb3412081de3e7d31c488e4730/266, root0:0 mode0644 single-link regular.
POSTCHECK_OK_NO_DISCOVERY_RUN.

No account/service/PAM/sshd changes, root discovery, /www business access, database/content/env reads, export, rollback/recover, B Harness authentication retry or key/agent/ACL operation. Delivery and transaction stage/backups retained. This is infrastructure update acceptance only, not actual data inventory/backup acceptance. All calls synchronous exit0 except documented initial pre-mutation syntax error; no active jobs.

## B user next command — awaiting lead review
Use existing installed config (no changes):
```powershell
& 'C:\Program Files\OpenSSH\ssh.exe' -F 'D:\Code\temuproductanlay-pg-foundation-20261115\artifacts\requirements\pg-foundation-20261115\attempt21-mail-parent-candidate\interactive\B-C.ssh-config' temu-c-channel inventory-discovery
"EXIT=$LASTEXITCODE"
```
This runs fixed metadata-only discovery as uid49371, not root; no arbitrary command or data contents. Return JSON and EXIT, unexpected error stop without auth retry or permission changes. Active DATA_DIR remains unresolved until evidence supports it.
