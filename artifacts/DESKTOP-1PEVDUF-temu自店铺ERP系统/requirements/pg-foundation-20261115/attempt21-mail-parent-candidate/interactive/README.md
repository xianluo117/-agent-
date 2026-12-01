# B-to-C interactive user-manual checks — not executed by this agent

These are public-only artifacts. Root reports C provisioning completed once: absent -> apply exit0 -> complete exit0; account/group49371 exists, dedicated tree is root-owned, and no mail leaf exists. This is root-reported state, not independently observed here. Runtime login remains unverified.

Only the human on B should run the following PowerShell commands, one check at a time. No automatic loop or retry. Stop on any unexpected exit/result; do not run subsequent checks after a failed prerequisite. No real-file negative test, arbitrary shell, data read or production operation is requested.

## 1. Identity

```powershell
& 'C:\Program Files\OpenSSH\ssh.exe' -F 'D:\Code\temuproductanlay-pg-foundation-20261115\artifacts\requirements\pg-foundation-20261115\attempt21-mail-parent-candidate\interactive\B-C.ssh-config' temu-c-channel identity
$IdentityExit = $LASTEXITCODE
Write-Output "identity exit=$IdentityExit"
```

Expected exit0 and these identity fields:

```text
channel=pg-channel-20261116-attempt15
uid=49371 gid=49371
hostname=kvm17711
```

## 2. Probe (only after expected identity succeeds)

```powershell
& 'C:\Program Files\OpenSSH\ssh.exe' -F 'D:\Code\temuproductanlay-pg-foundation-20261115\artifacts\requirements\pg-foundation-20261115\attempt21-mail-parent-candidate\interactive\B-C.ssh-config' temu-c-channel probe
$ProbeExit = $LASTEXITCODE
Write-Output "probe exit=$ProbeExit"
```

Expected exit0:

```text
channel=pg-channel-20261116-attempt15 protocol=1 identity,probe only
```

## 3. Exact harmless negative command (only after expected probe succeeds)

```powershell
& 'C:\Program Files\OpenSSH\ssh.exe' -F 'D:\Code\temuproductanlay-pg-foundation-20261115\artifacts\requirements\pg-foundation-20261115\attempt21-mail-parent-candidate\interactive\B-C.ssh-config' temu-c-channel 'not-allowed'
$NegativeExit = $LASTEXITCODE
Write-Output "not-allowed exit=$NegativeExit"
```

Expected exit126, with no business/file operation. Exit0 or any other unexpected result is not acceptance: stop and report it.

## Failure boundary

If any command exits255, report the exact exit and sanitized diagnostic: authentication/PAM/login remains unverified. Exit255 can also indicate transport or host-key verification failure; it does not identify the cause by itself. Do not automatically retry, change server/client permissions or authentication settings, autoaccept a host key, reload/unload the agent, or regenerate a key. There is no need to regenerate the existing key merely because login failed. Preserve the reported failure for root review.

The known_hosts and config bytes were supplied explicitly by root and are hash-checked; this agent performed no network host-key observation. Neither ssh.exe, ssh-add nor ssh-keygen was executed by the agent, and no private file or agent was accessed. No catalog skill matches creation/hash verification of these static public files. Existing sealed artifacts are not edited; this interactive subdirectory has its own three-file manifest and separate manifest seal.
