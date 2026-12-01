# Channel-only effective sshd configuration follow-up

Authorized by lead after initial precheck, read-only; no upload/apply/account change/business access/B auth retries. All three follow-up SSH probe processes exit0.

## Active config evidence
systemctl effective ssh.service ExecStart `/usr/sbin/sshd -D $SSHD_OPTS`, EnvironmentFiles `/etc/default/ssh` (optional). Extracted ONLY SSHD_OPTS field from that file: empty. Filtered current main daemon PID3230661 environment ONLY SSHD_OPTS: unset; no unrelated environment printed. Listener title previously `/usr/sbin/sshd -D [listener]`. Evidence supports default `/etc/ssh/sshd_config`, no configured -f override observed.

Recursively followed sshd_config Include patterns relative to /etc/ssh, printing ONLY Include and Match directives. Output only `/etc/ssh/sshd_config:12: Include /etc/ssh/sshd_config.d/*.conf`; no Match conditions in root/included files. Therefore no source addr/host-dependent Match is present in inspected current static configuration. B public egress remains UNKNOWN; no dummy Match source was fabricated and no -C was needed for these source-independent effective parameters.

`/usr/sbin/sshd -T -f /etc/ssh/sshd_config` exit0. Output filtered before reporting, not full config dump:
```
port 2243
listenaddress [::]:2243
listenaddress 0.0.0.0:2243
usepam yes
pubkeyauthentication yes
passwordauthentication yes
kbdinteractiveauthentication no
authenticationmethods any
strictmodes yes
authorizedkeysfile .ssh/authorized_keys .ssh/authorized_keys2
authorizedkeyscommand none
authorizedkeyscommanduser none
authorizedprincipalsfile none
authorizedprincipalscommand none
trustedusercakeys none
forcecommand none
chrootdirectory none
permituserenvironment no
x11forwarding yes
permittty yes
permituserrc yes
allowtcpforwarding yes
allowagentforwarding yes
allowstreamlocalforwarding yes
disableforwarding no
permitopen any
permitlisten any
```
No allowusers/denyusers/allowgroups/denygroups directives in effective output. Global permissive forwarding/PTY/rc does NOT represent dedicated-key access: reviewed authorized_keys restrict/no-* plus forced login shell is intended to narrow those, actual login/denial tests remain unverified. No global settings altered.

Actual isolated Python spwd import succeeded on3.11.2, with expected Python3.13 removal deprecation warning. No shadow values read/printed.

## Remaining limits
PAM account/shell/expiry policy and real login with locked password have not been validated. Effective config success is not authentication success. Root must assess whether further channel-only PAM precheck is required before apply. Disk configuration may differ from already-loaded daemon state if changed since launch; no service reload performed. C channel unchanged; no production directories accessed; no B source network request. Existing Harness agent denial remains separate even if C configuration later succeeds.
