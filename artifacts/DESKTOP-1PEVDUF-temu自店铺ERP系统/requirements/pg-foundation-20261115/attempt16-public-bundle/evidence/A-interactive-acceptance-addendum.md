# A supplementary future interactive acceptance commands

Source bundle remains sealed and unchanged. These commands are not executed. Use only after lead approves C precheck/apply, exact raw host public key is independently fingerprint-verified as SHA256:Cbhc+QW4gHjXVDu2Di+fL9S9ajGVV36LUurWPdpZCP0 and lead provides the dedicated B known_hosts file at the exact path below. Do not autoaccept or treat ssh-keyscan as independent verification.

B ED normal interactive PowerShell, using existing loaded key, no agent mutation:

```powershell
$Key = 'C:\Users\ED\.ssh\temu-migration-b-c3f6f1de2d7647b2be2335ab35dc8ba6'
$Known = 'D:\Code\temuproductanlay-pg-foundation-20261115\artifacts\requirements\pg-foundation-20261115\attempt16-public-bundle\C-known_hosts'
if (!(Test-Path -LiteralPath $Known -PathType Leaf)) { throw 'Reviewed C-known_hosts missing; stop' }
$Args = @('-F','NUL','-p','2243','-i',$Key,'-o','IdentitiesOnly=yes','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o',"UserKnownHostsFile=$Known",'-o','GlobalKnownHostsFile=NUL','-o','HostKeyAlgorithms=ssh-ed25519','-o','ForwardAgent=no','-o','ClearAllForwardings=yes','-o','RequestTTY=no','-o','ConnectTimeout=10','pgb_a15_5a6fa776@94.249.174.107')
& 'C:\Program Files\OpenSSH\ssh.exe' @Args identity
if ($LASTEXITCODE -ne 0) { throw 'Identity verification failed; preserve output and stop' }
& 'C:\Program Files\OpenSSH\ssh.exe' @Args probe
if ($LASTEXITCODE -ne 0) { throw 'Probe verification failed; preserve output and stop' }
```

Expected identity channel=pg-channel-20261116-attempt15, uid=49371 gid=49371, hostname=kvm17711; expected probe channel=pg-channel-20261116-attempt15 protocol=1 identity,probe only. No data reads/writes are enabled by this wrapper. A successful manual probe establishes only interactive B SSH ability, not B Harness agent reachability.

B Harness workspace-write agent query explicitly denied with exit2 `Error connecting to agent: Permission denied`; no retries or alternate authentication execution path were attempted. Restoring Harness agent reachability is a separate host execution-environment condition for an operator to resolve; do not modify preset, global permissions, agent service or private-key ACL as part of this task. User loading without -t is recorded as successful and distinct from Harness observability. C remains unconfigured as of this addendum.
