# Authorized C apply failure and partial-state evidence

Root explicitly approved exact stage and three reviewed deploy files. No business directories touched, no B agent/auth retry, no PAM/sshd/lock change, no install/restart. All stage/upload/apply/inspect jobs collected.

Stage /var/lib/pg-channel-a15-stage-20261116-1315 newly created root:root0700 after exact ancestor root/real-directory/no-group-other-write checks; no preexisting target. Only3 inputs uploaded; remote hashes/bytes matched:
- provision.py d317944fdb15377f942ebbed23fb88b360aa27fe4d3bba04227c294a6aa11aa1 12183
- restricted-wrapper.py 4d54d026498da63d64796874ad3165b696fd9d928ee90fbc0e5ffdd09ffe1a5b 831
- PUBLICkey.pub 16f23a656e32365893acb9d97f2bd5fc955fadaa8981c15225a905f4297fc94b 102

`python3 -I provision.py check`: state=absent; no remote connectivity or business validation
`python3 -I provision.py apply --approved LEAD-REVIEWED-EXACT-BUNDLE --channel-config-reviewed`: failed useradd exit3; outerSSH exit1. Exact command reported:
```
/usr/sbin/useradd --uid 49371 --gid pgb_a15_5a6fa776 --no-create-home --no-user-group --no-log-init --home-dir /var/lib/pg-channel-a15-5a6fa776 --shell /var/lib/pg-channel-a15-5a6fa776/restricted-wrapper --comment pg-channel-20261116-attempt15-5a6fa776 --password ! --key CREATE_MAIL_SPOOL=no --key SUB_UID_COUNT=0 --key SUB_GID_COUNT=0 pgb_a15_5a6fa776
```
Provision run() deliberately sent stderr/stdout DEVNULL, so the actual useradd diagnostic is LOST. No retry or trace performed. Python spwd DeprecationWarning expected, not failure.

Follow-up same original check exit0: state=partial. NSS exact user name/UID49371 absent; group name/GID49371 exists. Dedicated tree root0:0 mode0755, .ssh0755, receipt0600, wrapper0755, authorized_keys0644. Original check verifies exact receipt/content/modes/no extras.
Hashes:
- receipt.json 86268a26e89cff4354e4bad71df2e0f8b880b0fd50f7a8868953c36063bfec39
- .ssh/authorized_keys 714b1f186601250ea46e32b3623347320bf24ccb3412081de3e7d31c488e4730
- restricted-wrapper 4d54d026498da63d64796874ad3165b696fd9d928ee90fbc0e5ffdd09ffe1a5b

Read-only compatibility evidence: Debian passwd1:4.13+dfsg1-1+deb12u2; useradd --help exit0 supports --key KEY=VALUE overriding login.defs. Public login.defs explicitly defines SUB_UID_COUNT=65536 and SUB_GID_COUNT=65536 (MIN100000/MAX600100000). Installed man useradd documents both keys and exit3 `invalid argument to option`. Thus unknown-key-name explanation is NOT established and key names are documented. Zero count incompatibility is only a hypothesis, not observed diagnostic. No full shadow/subuid/subgid records read.

## Proposed next actions — not executed
1. Root review original exact bundle rollback command; original check accepts this owned partial state. Rollback removes only task group and exact receipt-owned tree, no user currently; stage retained. No recursive delete, kills or account DB restoration. Drift stops.
2. B static revision must preserve old bundle, retain safe bounded tool diagnostic instead of DEVNULL without exposing credentials, prove Debian-compatible no-subordinate-ID account strategy from source/docs, and independent review before any next C execution. Avoid blindly retrying useradd.
3. Root decision required for rollback and any new apply. Current C NOT_PROVISIONED / PARTIAL_OWNED_STATE, not usable channel.
