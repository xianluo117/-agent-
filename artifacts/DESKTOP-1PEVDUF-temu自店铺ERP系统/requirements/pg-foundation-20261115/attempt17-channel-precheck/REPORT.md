# attempt17 C channel infrastructure read-only precheck

Task pg-channel-20261116; attempt17-channel-precheck; A authorized channel-only root inspection. No C Harness/session or business acceptance. No upload, account creation, apply, project access, host private-key access, agent forwarding or B authentication attempt.

## Observed
- A native SSH with existing explicit config, BatchMode=yes and StrictHostKeyChecking=yes succeeded: hostname kvm17711, root, effective UID/GID 0/0.
- Read ONLY public /etc/ssh/ssh_host_ed25519_key.pub; saved exact public key C-host-ed25519.pub alongside this report. Local ssh-keygen -lf -E sha256 exit0 returns SHA256:Cbhc+QW4gHjXVDu2Di+fL9S9ajGVV36LUurWPdpZCP0, exact trusted match.
- /usr/bin/python3 3.11.2; spwd find_spec present. Presence not yet actual spwd import/check-script execution.
- ssh.service FragmentPath=/lib/systemd/system/ssh.service; ExecStart=/usr/sbin/sshd -D $SSHD_OPTS; MainPID=3230661.
- Exact existing daemon /proc/3230661/cmdline (only this daemon metadata) displays `sshd: /usr/sbin/sshd -D [listener] 0 of 10-100 startups`. Active title may hide original options; explicit nondefault config is not proven absent.
- /etc/ssh/sshd_config exists; current active config linkage remains unproven beyond default candidate and service invocation. No full config dumped.
- Existing /usr/sbin/useradd, groupadd, userdel, groupdel confirmed paths exist; executability/tool behavior not yet tested.
- getent passwd/group both exact pgb_a15_5a6fa776 and numeric49371 returned absent. This is momentary NSS collision check, not a future lock or guarantee.

## Pending before apply
- B public egress/source IP is UNKNOWN. Registered 192.168.1.170 is LAN SSH destination, not proof of C-visible B addr. No external B request or new B authentication was attempted; no Match addr value was fabricated. Root must choose an approved independent source determination step or user can supply verified egress fact.
- Exact active sshd config and effective relevant Match/auth/PAM/lock settings remain unverified. No `sshd -T -C` executed with invented source.
- Python spwd actual import and script check, trusted ancestors/account receipt filesystem checks, C effective channel auth precheck remain gates.
- B Harness agent query denied previously; user successful interactive reload is distinct. Even future C account setup alone does not prove automated B access.

## Failures retained
First command failed remote bash parse due Windows argument quote removal, exit1 before execution; reformatted stdin script then returned useful output but last line `true\r` failed exit1. Final base64-text decoded bash script is merely read-only quoting transport (no policy boundary encountered), exit0 confirmed daemon/collisions/tools. No changes or duplicate mutation occurred.

## Four states
SSH A-C identity and host public fingerprint verified; remote probe processes exited; C Harness not started/not required for separately authorized infrastructure precheck; business NOT_VALIDATED. No apply/upload performed. Return to root for remaining script review and source/config decision.
