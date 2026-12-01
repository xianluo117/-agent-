# C attempt21 approved execution result

Root authorization m01402. New staging /var/lib/pg-channel-a21-stage-20261116-1412 was absent and root-safe ancestors verified; created root0:0 mode0700. Inline Python transport quoting failed SyntaxError before any mutation; corrected base64 stdin script succeeded. No apply retry.

Refreshed identity kvm17711 euid/gid0; host public key matched pinned ED25519 SHA256:Cbhc+QW4gHjXVDu2Di+fL9S9ajGVV36LUurWPdpZCP0. ssh.service PID3230661, default ExecStart/empty SSHD_OPTS, Include with no Match, relevant sshd -T parameters matched prior evidence. Dedicated name and49371 user/group plus channel tree absent. Exact mail metadata /var/mail0:8/02775; /var/spool/mail root link ../mail; both dedicated leaves absent. Earlier precheck still asserted unused attempt20stage absent; actual new attempt21stage separately asserted absent immediately before mkdir.

Only3 approved public files uploaded. Local and C SHA256:
- provision.py dfc05faa23120ebecb44cec6be50619a66597b5f09bbae45143909a70bf964b1
- restricted-wrapper.py 4d54d026498da63d64796874ad3165b696fd9d928ee90fbc0e5ffdd09ffe1a5b
- PUBLICkey.pub 16f23a656e32365893acb9d97f2bd5fc955fadaa8981c15225a905f4297fc94b

Exact commands, native strict-host/BatchMode root SSH, no service changes:
```
/usr/bin/python3 -I /var/lib/pg-channel-a21-stage-20261116-1412/provision.py check
state=absent; no remote connectivity or business validation
exit0

/usr/bin/python3 -I /var/lib/pg-channel-a21-stage-20261116-1412/provision.py apply --approved LEAD-REVIEWED-EXACT-BUNDLE --channel-config-reviewed
provisioned; SSH authentication still unverified
APPLY_EXIT=0
NOTICE: tool=useradd exit=0 stderr=PINNED_UID_OUTSIDE_SYSTEM_AUTO_RANGE truncated=false

/usr/bin/python3 -I /var/lib/pg-channel-a21-stage-20261116-1412/provision.py check
state=complete; no remote connectivity or business validation
CHECK_EXIT=0
```
All3 emitted expected spwd removal-in-Python3.13 DeprecationWarning at provision.py:343. No account-tool failure or partial state. Stage retained for audit; no rollback.

Postmetadata actual account pgb_a15_5a6fa776 uid/gid49371 home /var/lib/pg-channel-a15-5a6fa776 shell /var/lib/pg-channel-a15-5a6fa776/restricted-wrapper; group same49371. All following owned0:0:
- stage0700 dev2049 inode1085313
- channel root0755 inode1085317
- .ssh0755 inode1085319
- authorized_keys0644 inode1085321
- restricted-wrapper0755 inode1085320
- receipt.json0600 inode1085318
Mail /var/mail0:8/02775 dev2049 inode621, alias0:0/0777 inode622 ../mail. Both dedicated leaf paths ABSENT after apply.

No PAM/sshd/global permission/service modification, business read/export, B agent/authentication retry. C state complete is provisioning only, not B login acceptance. User B interaction still required for identity/probe and harmless not-allowed exit126. No key regeneration requested.
