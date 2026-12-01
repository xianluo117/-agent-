# attempt16-public-bundle — complete public-input delivery / STOP

Task pg-channel-20261116; requirement pg-foundation-20261115; branch req/pg-foundation-20261115; session session-5a6fa776-c573-43c6-8dae-463872d35d4f. Base dd1ca17d55643718161143865fdda061a3645a30; inherited fullDiff dbf2a50940848a9e72a32abcae34e223cff552c78e07061dde9d8129cdf6c88f (not regenerated).

No applicable AGENTS.md was found in workspace or checked D:\ / D:\Code ancestors. Available skills were reviewed; browser skill does not apply. Agent query hit the documented sandbox boundary, not an unexpected workspace ACL fault; no ACL-diagnosis repair or retry is warranted. No policy/preset/source/production changes, ACL/key/agent mutations, C connection, keyscan, apply, installation or service operation occurred.

## Exact deploy inputs
All three are siblings in:
`D:\Code\temuproductanlay-pg-foundation-20261115\artifacts\requirements\pg-foundation-20261115\attempt16-public-bundle\scripts\`

- `provision.py`: unchanged revision3 bytes, SHA256 `d317944fdb15377f942ebbed23fb88b360aa27fe4d3bba04227c294a6aa11aa1`.
- `restricted-wrapper.py`: unchanged revision3 bytes, SHA256 `4d54d026498da63d64796874ad3165b696fd9d928ee90fbc0e5ffdd09ffe1a5b`.
- `PUBLICkey.pub`: real public half copied byte-for-byte from the exact user-designated .pub. This is the ONLY new deploy input. HERE-relative lookup now works without moving/renaming the key separately.

The provision script intentionally retains account/tag/receipt revision3 constants; packaging is not a code or receipt redesign. No key-generation script is included or rerun. Revision3 historical statements of no key remain sealed historical evidence, superseded only by current observations here. Reviewed-script status is supplied by the user; this delivery does not self-approve deployment.

## B read-only observations and permission assessment
Observed WindowsIdentity: `DESKTOP-1PEVDUF\ED`; SID `S-1-5-21-533151087-2283670699-2648333728-1001`; machine `DESKTOP-1PEVDUF`; profile `C:\Users\ED`.

Exact private path (a FILE, not a dedicated directory):
`C:\Users\ED\.ssh\temu-migration-b-c3f6f1de2d7647b2be2335ab35dc8ba6`
Exact public path: the same path plus `.pub`.
Only Get-Item/Get-Acl metadata was inspected for the private file. No private content, hash, fingerprint-from-private, copy, mirror or encryption/passphrase inspection. Private material remains outside Git worktree.

Observed ACLs (all entries Allow; no deny entries observed):
| Object | Owner / inheritance | Principals and rights |
|---|---|---|
| Parent C:\Users\ED\.ssh | ED; inheritance enabled | inherited ED, SYSTEM, Administrators: FullControl; ContainerInherit/ObjectInherit; propagation None |
| Private file | ED; inheritance disabled | explicit SYSTEM/Administrators FullControl; ED Modify+Synchronize; no inheritance/propagation flags |
| Public file | ED; inheritance disabled | explicit SYSTEM/Administrators FullControl; ED Modify+Synchronize; Everyone ReadAndExecute+Synchronize; no inheritance/propagation flags |

SYSTEM SID S-1-5-18; Administrators S-1-5-32-544; Everyone S-1-1-0. Parent is a directory, both key paths are regular filesystem file entries (Archive); all three report reparse=false. No recursive directory listing, ancestor repair or permissions change performed.

Assessment: private-file discretionary access is limited to ED plus trusted SYSTEM/Administrators, with protected inheritance and no broad reader/write principal observed. ED Modify is narrower than the earlier draft's FullControl, so this is NOT an exact execution of the revision3 generator ACL recipe; it still provides ED file access without broad private-key exposure. Public Everyone read access is appropriate to public material and does not grant public-key write rights. Parent is not the draft's protected unique task directory; it inherits only the same trusted principals in this observation. Report actual state rather than silently changing it. These observations do not prove encryption, hardlink absence, every ancestor's integrity, agent service identity or runtime SSH acceptance; no broader audit is claimed. No fixes/retries are authorized or performed.

Public verification used exact existing `C:\Program Files\OpenSSH\ssh-keygen.exe -lf <exact .pub> -E sha256`; exit 0:
`256 SHA256:o6WOIZEOEZmDiV30GLvHbTTA0ESdX3U6x8nrSAqgFgo temu-migration-B-PC (ED25519)`.
Exact expected fingerprint MATCHED. This is the client public-key fingerprint, NOT C host trust.

Agent query used exact existing `C:\Program Files\OpenSSH\ssh-add.exe -l -E sha256`; exit 2, `Error connecting to agent: Permission denied`, with tool boundary `sandbox: file access denied under workspace-write mode`. No identities could be observed. **Matching agent identity is UNOBSERVABLE in this sandbox, not absent/unloaded.** User reports successful manual reload without -t after -t3600 failed; preserve that distinction. No listing retry, elevation, service change, add/delete/unload/reload or lifetime mutation occurred. No one-hour lifetime can be inferred; expiry is unverified. Public-key/ACL verification does not establish B agent reachability from this runtime.

## Four states
1. Delivery: COMPLETE_PUBLIC_INPUT_BUNDLE; exact script hashes preserved; stop for lead decision.
2. B identity: public fingerprint VERIFIED; permissions OBSERVED_AS_ABOVE; agent USER_REPORTED_LOADED / SANDBOX_QUERY_DENIED.
3. C: NOT_CONNECTED / NOT_PROVISIONED / HOST_RAW_KEY_UNVERIFIED.
4. Business: NOT_VALIDATED / NOT_ACCEPTED; Q2 stopped. Identity/probe-only stage, NOT a data channel.

## C root precheck — planned only, exact lead approval required
Target supplied but not independently verified: 94.249.174.107:2243; hostname kvm17711; project /www/wwwroot/temuproductanlay is NOT accessed or authorized. Host ED25519 expected fingerprint `SHA256:Cbhc+QW4gHjXVDu2Di+fL9S9ajGVV36LUurWPdpZCP0`. Obtain raw host PUBLIC key through independently trusted operator/console channel, compute its fingerprint and require exact match before a dedicated known_hosts entry `[94.249.174.107]:2243`. No autoaccept, TOFU or scan-as-independent-proof.

A may use its already-approved root identity only AFTER exact bundle/operation lead approval, no sudo/shared-root/A-key copying/agent forwarding. This is channel-only precheck/setup, never business precheck. Stage only the three exact deploy files as siblings in a separately approved root-controlled non-project directory; retain hashes/bytes from manifest and compare before any execution. No wildcard/recursive workspace transfer. Staging location is deliberately not fabricated or preauthorized.

Require effective UID AND GID 0; trusted ancestors; no nonzero-GID setgid inheritance; no concurrent unrelated root account/path changes. Existing /usr/bin/python3 with spwd, useradd/groupadd/userdel/groupdel and Linux /proc must be available. Missing spwd (Python3.13+) refuses before mutation; do not install/search/replace prerequisites. Fixed account/group pgb_a15_5a6fa776, UID/GID 49371 must be absent or exactly match owned complete state; collisions refuse and preserve.

Operator must approve exact active sshd binary/config and B source/hostname before scoped effective configuration evaluation:
```
<approved-existing-sshd> -T -f <approved-active-config> -C user=pgb_a15_5a6fa776,addr=<approved-B-source-IP>,host=<approved-B-hostname>,laddr=94.249.174.107,lport=2243
```
Review only channel-relevant pubkey/authenticationmethods, usepam/account lock/expiry/shell policy, authorizedkeysfile/command, certificate/principals trust, strictmodes, forcecommand, environment/user-rc, chroot, allow/deny users/groups, forwarding and PTY settings including Match effects. Do not export full configuration or read host private keys/business files. Locked password `!` can block pubkey login depending on OS/PAM; config precheck is not a successful-login promise. No unlock, PAM/sshd/shells edit, reload/restart or global client change. Incompatibility => stop/new lead decision.

## Future check/apply and impacts — NOT RUN
In the approved staging directory with all three sibling files, existing A root only:
```
/usr/bin/python3 -I provision.py check
/usr/bin/python3 -I provision.py apply --approved LEAD-REVIEWED-EXACT-BUNDLE --channel-config-reviewed
/usr/bin/python3 -I provision.py check
```
Tokens acknowledge prior review; they are not authorization. Check reads dedicated state/account metadata, not project or business data. Apply writes only new channel tree `/var/lib/pg-channel-a15-5a6fa776` plus ordinary account/group/shadow utility records and associated audit/backups. Home/.ssh root:root0755; authorized_keys root:root0644; wrapper0755; receipt0600. Each new inode is checked UID/GID0; full filesystem is verified before groupadd and useradd. No supplementary groups, mail spool, home skeleton or subuid/subgid allocation; no sudo, install, project chmod/chown, dbwrite, productionread/export or service stop.

Exact complete state => no-op. Any foreign account/UID/GID/path, symlink/hardlink/mode/content drift or unexpected file => refuse, do not adopt/overwrite. Partial apply refuses automatic resume. No claim of crash atomicity; pre-receipt crash requires manual review. Cooperating lock is advisory, not a hostile-root defense.

Wrapper remains forced command AND login shell, accepts exact `identity` or `probe`, no arguments/arbitrary shell/filesystem/business reads/writes. Key restrictions deny forwarding, PTY, X11 and user rc. Unknown future paths require later exact approval and reviewed wrapper revision. Successful identity/probe is not business acceptance.

## Future rollback — separate approval, NOT RUN
With the SAME exact bundle including public key:
```
/usr/bin/python3 -I provision.py rollback --approved LEAD-REVIEWED-EXACT-BUNDLE
```
Absent => no-op. Verifies dedicated receipt/state/content/modes/groups, refuses unexpected resources or active dedicated UID processes. Removes only owned dedicated account/group and exact fixed files; no userdel -r, recursive deletion, process kill or service stop. Drift, missing receipt/prerequisites => preserve and request review. Audit records/backups remain; rollback is not byte-identical restoration of system account databases. No unreviewed cleanup or key/agent deletion is included.

## Evidence, validation and mirror boundary
Original50 files and full revision3 bundle including its manifest/seal are checked unchanged. Scripts copied with exact user-approved hashes; public source/destination bytes compared by PUBLIC-only hashes and fingerprint. No private hash exists. Runtime provisioning remains untested; no script apply/check/rollback invocation occurs locally or on C.

mirror-allowlist.json contains exact public-safe source/destination-relative paths, SHA256 and bytes for this delivery only. No source/patch/db/env/private key or agent contents are allowlisted. Destination root remains unassigned, no transfer. Manifest is sealed separately to avoid self-reference. Stop with complete delivery; lead must resolve remaining host trust, agent-runtime observability and C precheck gates before any connection/apply.
